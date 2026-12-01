"""Patched RAG Store: Frozen read-only books table + companion live_research_chunks + prefiltered FTS/Vector + max-pooled RRF."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import logging
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import sys
try:
    import lancedb
    from lancedb.index import FTS
except ImportError:
    from backend import _compat_lancedb as lancedb  # type: ignore[no-redef]
    from backend._compat_lancedb import FTS  # type: ignore[no-redef]
    sys.modules.setdefault("lancedb", lancedb)
    sys.modules.setdefault("lancedb.index", lancedb.index)
try:
    import pyarrow as pa
except ImportError:
    from backend._compat_lancedb import pa  # type: ignore[no-redef]

import time
from backend.config import get_domain_profile, settings
from backend.telemetry_engine import telemetry
from backend.nemotron_control_plane.nim_proxy import NIMProxyClient
from backend.nemotron_control_plane.router import ModelRouter

_logger = logging.getLogger(__name__)
_SAFE_TOKEN_RE = re.compile(r"^[a-zA-Z0-9_\-:./ &(),]+$")
_FTS_STRIP_RE = re.compile(r"[^\w\s.\-]")


def _sanitize_token(val: str) -> str:
    v = (val or "").strip()
    if not v or not _SAFE_TOKEN_RE.match(v):
        raise ValueError(f"Unsafe filter token rejected: {val!r}")
    return v


def _build_where_clause(
    *,
    domains: list[str] | None = None,
    source_types: list[str] | None = None,
    topic_slug: str | None = None,
    now_iso: str | None = None,
) -> str | None:
    clauses: list[str] = []
    if domains:
        d_conds = [f"array_has(domains, '{_sanitize_token(d)}')" for d in domains]
        clauses.append(f"({' OR '.join(d_conds)})")
    if source_types:
        s_conds = [f"source_type = '{_sanitize_token(st)}'" for st in source_types]
        clauses.append(f"({' OR '.join(s_conds)})")
    if topic_slug:
        clauses.append(f"topic_slug = '{_sanitize_token(topic_slug)}'")
    if now_iso:
        clauses.append(f"expires_at >= '{_sanitize_token(now_iso)}'")
    return " AND ".join(clauses) if clauses else None


def _normalize_domains(raw_domains: Any) -> set[str]:
    out: set[str] = set()
    for item in raw_domains or []:
        for part in str(item).split(","):
            p = part.strip()
            if p:
                out.add(p)
    return out


def _passes_postfilter(
    row: dict[str, Any],
    *,
    domains: list[str] | None = None,
    source_types: list[str] | None = None,
    topic_slug: str | None = None,
    now_iso: str | None = None,
) -> bool:
    if domains:
        row_domains = _normalize_domains(row.get("domains"))
        target_domains = _normalize_domains(domains)
        if not (row_domains & target_domains):
            return False
    if source_types and row.get("source_type") not in source_types:
        return False
    if topic_slug and row.get("topic_slug") != topic_slug:
        return False
    if now_iso and (row.get("expires_at") or "") < now_iso:
        return False
    return True


def slice_markdown_safely(text: str, max_chars: int = 18000) -> str:
    """Trim Markdown at paragraph/table boundaries without splitting $$...$$ or Markdown tables."""
    if not text or len(text) <= max_chars:
        return text or ""
    blocks = text.split("\n\n")
    out: list[str] = []
    cur_len = 0
    for blk in blocks:
        add_len = len(blk) + (2 if out else 0)
        if cur_len + add_len > max_chars:
            if not out:
                # Single oversized block: trim at line boundary
                lines = blk.splitlines()
                line_buf: list[str] = []
                l_len = 0
                for ln in lines:
                    if l_len + len(ln) + 1 > max_chars:
                        break
                    line_buf.append(ln)
                    l_len += len(ln) + 1
                return "\n".join(line_buf) if line_buf else blk[:max_chars]
            break
        out.append(blk)
        cur_len += add_len
    return "\n\n".join(out)


def make_live_research_schema(dim: int = 1024) -> pa.Schema:
    """Exact companion schema from API_AND_SCHEMA_CONTRACT.md §3.2."""
    return pa.schema(
        [
            pa.field("chunk_id", pa.string()),
            pa.field("parent_id", pa.string()),
            pa.field("doc_id", pa.string()),
            pa.field("source_type", pa.string()),
            pa.field("topic_slug", pa.string()),
            pa.field("published_date", pa.string()),
            pa.field("source_url", pa.string()),
            pa.field("publisher", pa.string()),
            pa.field("angle", pa.string()),
            pa.field("credibility_score", pa.int32()),
            pa.field("expires_at", pa.string()),
            pa.field("domains", pa.list_(pa.string())),
            pa.field("text_bm25", pa.string()),
            pa.field("markdown_text", pa.string()),
            pa.field("vector", pa.list_(pa.float32(), dim)),
        ]
    )


def coalesce_page_spans(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge overlapping or adjacent ±2-page spans from the same book into unbroken reading passages."""
    if not hits:
        return []
    by_book: dict[str, list[dict[str, Any]]] = {}
    for h in hits:
        by_book.setdefault(h["book_id"], []).append(h)

    merged: list[dict[str, Any]] = []
    for _, items in by_book.items():
        items.sort(key=lambda x: (x["page_start"], -x["logit"]))
        cur = dict(items[0])
        for nxt in items[1:]:
            if nxt["page_start"] <= cur["page_end"] + 1:
                cur["page_end"] = max(cur["page_end"], nxt["page_end"])
                cur["logit"] = max(cur["logit"], nxt["logit"])
                cur["has_visuals"] = cur.get("has_visuals", False) or nxt.get("has_visuals", False)
                cur["visual_blob_paths"] = sorted(
                    set(cur.get("visual_blob_paths", [])) | set(nxt.get("visual_blob_paths", []))
                )
            else:
                merged.append(cur)
                cur = dict(nxt)
        merged.append(cur)

    merged.sort(key=lambda x: x["logit"], reverse=True)
    return merged


class BookRAGStore:
    """Frozen read-only books table + companion live_research_chunks table in library.lancedb."""

    LIVE_TABLE_NAME = "live_research_chunks"

    def __init__(
        self,
        sqlite_path: Path | None = None,
        lancedb_dir: Path | None = None,
        embed_dim: int | None = None,
    ):
        self.sqlite_path = Path(sqlite_path or settings.expanded_sqlite_path())
        self.lancedb_dir = Path(lancedb_dir or settings.expanded_lancedb_path())
        self.embed_dim = embed_dim or settings.embed_dimensions
        self.lancedb_dir.mkdir(parents=True, exist_ok=True)
        self.conn = lancedb.connect(str(self.lancedb_dir))

        existing_tables = self.conn.list_tables()
        if hasattr(existing_tables, "tables"):
            existing_tables = existing_tables.tables
        existing_set = set(existing_tables)

        # Auto-detect frozen book table (retrieval_units or books_chunks) without mutating it
        if "retrieval_units" in existing_set:
            self.books_table_name = "retrieval_units"
            self.books_table = self.conn.open_table("retrieval_units")
        elif "books_chunks" in existing_set:
            self.books_table_name = "books_chunks"
            self.books_table = self.conn.open_table("books_chunks")
        else:
            self.books_table_name = "books_chunks"
            self.books_table = None

        if self.LIVE_TABLE_NAME not in existing_set:
            self.live_table = self.conn.create_table(
                self.LIVE_TABLE_NAME, schema=make_live_research_schema(self.embed_dim)
            )
        else:
            self.live_table = self.conn.open_table(self.LIVE_TABLE_NAME)

    def count_books_rows(self) -> int:
        if self.books_table is None:
            return 0
        return int(self.books_table.count_rows())

    def count_live_rows(self) -> int:
        return int(self.live_table.count_rows())

    def _sqlite_ro(self) -> sqlite3.Connection:
        uri = f"{self.sqlite_path.resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=10000")
        return conn

    def _get_expanded_pages(self, book_id: str, page_start: int, page_end: int) -> list[dict[str, Any]]:
        if not self.sqlite_path.exists():
            return []
        t0 = time.monotonic()
        conn = self._sqlite_ro()
        try:
            rows = conn.execute(
                "SELECT page_num, source_url, markdown_text, visual_blob_path FROM pages "
                "WHERE book_id = ? AND page_num BETWEEN ? AND ? ORDER BY page_num ASC",
                (book_id, page_start, page_end),
            ).fetchall()
            out = [dict(r) for r in rows]
            b_out = sum(len(str(r.get("markdown_text") or "").encode("utf-8", errors="ignore")) for r in out)
            telemetry.record_db_io(
                db_engine="sqlite",
                operation="page_span_expand",
                table_name="pages",
                bytes_in=64,
                bytes_out=b_out,
                rows_read=len(out),
                pages_used=max(1, len(out)),
                latency_ms=(time.monotonic() - t0) * 1000.0,
                detail=f"{book_id} p.{page_start}-{page_end} ({len(out)} pages)",
            )
            return out
        except sqlite3.Error:
            return []
        finally:
            conn.close()

    def upsert_live_research(self, records: list[dict[str, Any]]) -> int:
        """Upsert live web research chunks into companion live_research_chunks (never touches books table)."""
        if not records:
            return 0
        # Deduplicate by chunk_id
        for rec in records:
            cid = _sanitize_token(str(rec["chunk_id"]))
            try:
                self.live_table.delete(f"chunk_id = '{cid}'")
            except Exception:
                pass
        t0 = time.monotonic()
        self.live_table.add(records)
        try:
            self.live_table.create_index("text_bm25", config=FTS(), replace=True)
        except Exception:
            pass
        b_in = sum(len(str(r.get("markdown_text") or "").encode("utf-8", errors="ignore")) + 4096 for r in records)
        telemetry.record_db_io(
            db_engine="lancedb",
            operation="upsert_live_chunks",
            table_name=self.LIVE_TABLE_NAME,
            bytes_in=b_in,
            bytes_out=0,
            rows_read=0,
            rows_written=len(records),
            pages_used=len(records),
            latency_ms=(time.monotonic() - t0) * 1000.0,
            detail=f"upserted {len(records)} live research chunks",
        )
        return len(records)

    def purge_expired_live(self, now_iso: str | None = None) -> None:
        """Delete expired rows from live_research_chunks only (books table remains untouched)."""
        cutoff = _sanitize_token(now_iso or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        try:
            self.live_table.delete(f"expires_at < '{cutoff}'")
        except Exception:
            pass

    async def index_book(
        self,
        router: ModelRouter,
        book_id: str,
        rows: list[dict[str, Any]],
        *,
        defer_index_rebuild: bool = True,
        priority: int = 3,
    ) -> int:
        """Patched book indexer: semaphore=4, pre-delete book_id, gated FTS rebuild."""
        if self.books_table is None:
            raise RuntimeError("Books table does not exist")
        safe_bid = _sanitize_token(book_id)
        try:
            self.books_table.delete(f"book_id = '{safe_bid}'")
        except Exception:
            pass

        sem_embed = asyncio.Semaphore(4)
        batch_size = 64
        batches = [rows[i : i + batch_size] for i in range(0, len(rows), batch_size)]
        embedded_rows: list[dict[str, Any]] = []

        async def _embed_b(b: list[dict[str, Any]]) -> None:
            async with sem_embed:
                vecs = await router.embed_batch(
                    [r["text_bm25"] for r in b], input_type="passage", priority=priority
                )
                for r, v in zip(b, vecs):
                    item = dict(r)
                    item["vector"] = v
                    embedded_rows.append(item)

        await asyncio.gather(*(_embed_b(b) for b in batches))
        if embedded_rows:
            self.books_table.add(embedded_rows)
            if not defer_index_rebuild:
                self.finalize_books_index()
        return len(embedded_rows)

    def finalize_books_index(self) -> None:
        """Explicit one-shot FTS + optimize for books table after batch ingestion only."""
        if self.books_table is not None:
            self.books_table.create_index("text_bm25", config=FTS(), replace=True)
            self.books_table.optimize()

    async def hybrid_retrieve_and_expand(
        self,
        router: ModelRouter,
        query: str,
        *,
        table_target: Literal["books", "live"] = "books",
        domains: list[str] | None = None,
        source_types: list[str] | None = None,
        topic_slug: str | None = None,
        top_k: int = 10,
        expand_margin: int = 2,
        priority: int = 1,
        max_visual_pages: int = 2,
    ) -> list[dict[str, Any]]:
        """Prefiltered Vector + FTS retrieval with max-pooled RRF and safe Markdown trimming."""
        tbl = self.live_table if table_target == "live" else self.books_table
        if tbl is None or tbl.count_rows() == 0:
            return []

        profile = get_domain_profile(domains[0] if domains else "general")
        w_dense = float(profile["dense_weight"])
        w_bm25 = float(profile["bm25_weight"])

        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if table_target == "live" else None
        where_clause = _build_where_clause(
            domains=domains,
            source_types=source_types,
            topic_slug=topic_slug if table_target == "live" else None,
            now_iso=now_iso,
        )

        q_vec = (await router.embed_batch([query], input_type="query", priority=priority))[0]
        if table_target == "live":
            q_vec = [float(x) for x in q_vec]

        fts_query = _FTS_STRIP_RE.sub(" ", query or "").strip() or "concept"

        def _run_search(active_where: str | None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
            vec_q = tbl.search(q_vec, vector_column_name="vector").limit(60)
            if active_where:
                vec_q = vec_q.where(active_where, prefilter=True)
            v_hits = [
                r
                for r in vec_q.to_list()
                if _passes_postfilter(
                    r,
                    domains=domains if active_where is None else domains,
                    source_types=source_types,
                    topic_slug=topic_slug if table_target == "live" else None,
                    now_iso=now_iso,
                )
            ]

            try:
                fts_q = tbl.search(fts_query, query_type="fts").limit(60)
                if active_where:
                    fts_q = fts_q.where(active_where, prefilter=True)
                f_hits = [
                    r
                    for r in fts_q.to_list()
                    if _passes_postfilter(
                        r,
                        domains=domains,
                        source_types=source_types,
                        topic_slug=topic_slug if table_target == "live" else None,
                        now_iso=now_iso,
                    )
                ]
            except Exception as exc:
                _logger.warning("Tantivy FTS search failed (falling back to dense-only): %s", exc)
                f_hits = []
            return v_hits, f_hits

        t_ldb = time.monotonic()
        vec_hits, fts_hits = _run_search(where_clause)
        # If prefilter starved comma-joined domains on frozen books table, retry without domain prefilter reusing q_vec
        if not vec_hits and not fts_hits and domains and table_target == "books":
            unfiltered_where = _build_where_clause(domains=None, source_types=source_types, topic_slug=None, now_iso=None)
            vec_hits, fts_hits = _run_search(unfiltered_where)
            if not vec_hits and not fts_hits and source_types:
                vec_hits, fts_hits = _run_search(None)
        scanned_cnt = len(vec_hits) + len(fts_hits)
        b_ldb_out = sum(len(str(r.get("text_bm25") or r.get("markdown_text") or "").encode("utf-8", errors="ignore")) for r in (vec_hits + fts_hits))
        telemetry.record_db_io(
            db_engine="lancedb",
            operation=f"hybrid_vector_fts_{table_target}",
            table_name=self.LIVE_TABLE_NAME if table_target == "live" else self.books_table_name,
            bytes_in=len((query or "").encode("utf-8", errors="ignore")) + 2048,
            bytes_out=b_ldb_out,
            rows_read=scanned_cnt,
            rows_written=0,
            pages_used=max(1, len({r.get("parent_id", i) for i, r in enumerate(vec_hits + fts_hits)})),
            latency_ms=(time.monotonic() - t_ldb) * 1000.0,
            detail=f"query={query[:64]!r} (vec={len(vec_hits)}, fts={len(fts_hits)})",
        )

        # Max-pooling RRF within each modality separately, then sum across modalities
        vec_best: dict[str, float] = {}
        fts_best: dict[str, float] = {}
        live_by_parent: dict[str, dict[str, dict[str, Any]]] = {}

        for rank, row in enumerate(vec_hits, start=1):
            pid = row["parent_id"]
            score = w_dense / (60.0 + rank)
            if score > vec_best.get(pid, 0.0):
                vec_best[pid] = score
            if table_target == "live":
                cid = str(row.get("chunk_id") or id(row))
                live_by_parent.setdefault(pid, {})[cid] = row

        for rank, row in enumerate(fts_hits, start=1):
            pid = row["parent_id"]
            score = w_bm25 / (60.0 + rank)
            if score > fts_best.get(pid, 0.0):
                fts_best[pid] = score
            if table_target == "live":
                cid = str(row.get("chunk_id") or id(row))
                live_by_parent.setdefault(pid, {})[cid] = row

        rrf_scores: dict[str, float] = {
            pid: vec_best.get(pid, 0.0) + fts_best.get(pid, 0.0)
            for pid in (set(vec_best) | set(fts_best))
        }

        ranked_pids = sorted(rrf_scores, key=lambda pid: rrf_scores[pid], reverse=True)[:50]
        if not ranked_pids:
            return []

        if table_target == "live":
            results: list[dict[str, Any]] = []
            for pid in ranked_pids[:top_k]:
                chunks = list(live_by_parent.get(pid, {}).values())
                if not chunks:
                    continue
                md = "\n\n".join(c.get("markdown_text", "") for c in chunks)
                first = chunks[0]
                results.append(
                    {
                        "book_id": first.get("doc_id", pid),
                        "parent_id": pid,
                        "page_start": 1,
                        "page_end": 1,
                        "logit": rrf_scores[pid],
                        "has_visuals": False,
                        "visual_blob_paths": [],
                        "source_url": first.get("source_url", ""),
                        "publisher": first.get("publisher", ""),
                        "expanded_markdown": slice_markdown_safely(md, 18000),
                    }
                )
            return results

        # Leg B: Frozen Books table -> hydrate parent_sections from SQLite WAL read-only
        parents: list[dict[str, Any]] = []
        if self.sqlite_path.exists():
            conn = self._sqlite_ro()
            try:
                for pid in ranked_pids[:20]:
                    row = conn.execute("SELECT * FROM parent_sections WHERE parent_id = ?", (pid,)).fetchone()
                    if row:
                        parents.append(dict(row))
            except sqlite3.Error as exc:
                _logger.warning("SQLite parent_sections hydration error: %s", exc)
                parents = []
            finally:
                conn.close()

        if not parents:
            return []

        passages: list[dict[str, Any]] = []
        for p in parents:
            entry: dict[str, Any] = {"text": slice_markdown_safely(p["markdown_text"], 4000)}
            if p.get("has_visuals") and max_visual_pages > 0:
                v_pages = json.loads(p.get("visual_pages_json") or "[]")
                for vp in v_pages[:1]:
                    blob_p = settings.page_blobs_dir / p["book_id"] / f"p{int(vp):05d}.webp"
                    if blob_p.exists() and blob_p.stat().st_size < 400_000:
                        jpg_b = NIMProxyClient.to_jpeg_bytes(blob_p.read_bytes())
                        b64 = base64.b64encode(jpg_b).decode("ascii")
                        entry["image"] = f"data:image/jpeg;base64,{b64}"
                        break
            passages.append(entry)

        try:
            rankings = await router.rerank(query, passages, priority=priority)
            ordered_items = sorted(rankings, key=lambda r: r.get("logit", -999), reverse=True)[:top_k]
        except Exception as exc:
            _logger.warning("Rerank failed (falling back to RRF order): %s", exc)
            ordered_items = [
                {"index": i, "logit": rrf_scores.get(parents[i]["parent_id"], 0.0)}
                for i in range(min(top_k, len(parents)))
            ]

        raw_spans: list[dict[str, Any]] = []
        for item in ordered_items:
            par = parents[int(item["index"])]
            lo = max(1, int(par["page_start"]) - expand_margin)
            hi = int(par["page_end"]) + expand_margin
            raw_spans.append(
                {
                    "book_id": par["book_id"],
                    "parent_id": par["parent_id"],
                    "page_start": lo,
                    "page_end": hi,
                    "logit": float(item.get("logit", 0.0)),
                    "has_visuals": bool(par.get("has_visuals")),
                    "visual_blob_paths": [],
                }
            )

        coalesced = coalesce_page_spans(raw_spans)
        for span in coalesced:
            pages = self._get_expanded_pages(span["book_id"], span["page_start"], span["page_end"])
            span["expanded_markdown"] = "\n\n".join(
                f"<!-- p.{p['page_num']} | {p.get('source_url') or span['book_id']} -->\n{p['markdown_text']}"
                for p in pages
            )
            span["visual_blob_paths"] = [p["visual_blob_path"] for p in pages if p.get("visual_blob_path")]
        return coalesced

    def retrieve_book_range_passages(
        self,
        *,
        primary_resource_title: str = "",
        reading_range: str = "",
        topic: str = "",
        verified_url: str = "",
        max_pages: int = 16,
    ) -> list[dict[str, Any]]:
        """Target the exact primary textbook and TOC/page span from catalog.sqlite."""
        if not self.sqlite_path.exists() or not (primary_resource_title or reading_range or verified_url):
            return []

        conn = self._sqlite_ro()
        try:
            book_cols = {r[1] for r in conn.execute("PRAGMA table_info(books)").fetchall()}
            author_col = "authors_json" if "authors_json" in book_cols else ("author" if "author" in book_cols else "'' AS authors_json")
            url_col = "source_url" if "source_url" in book_cols else "'' AS source_url"
            books = conn.execute(f"SELECT book_id, title, {author_col} AS authors_col, {url_col} AS source_url, total_pages FROM books").fetchall()

            best_book: dict[str, Any] | None = None
            best_score = 0

            # 1a. Exact source_url match first when available
            if verified_url:
                v_norm = verified_url.strip().rstrip("/").lower()
                for b in books:
                    b_url = str(b["source_url"] or "").strip().rstrip("/").lower()
                    if b_url and b_url == v_norm:
                        best_book = dict(b)
                        best_score = 100
                        break

            # 1b. Title + author token fallback (preserving hyphens & Roman numerals)
            if not best_book:
                clean_title = re.split(r"[—–(]", primary_resource_title or "")[0].strip()
                title_tokens = [
                    t.lower()
                    for t in re.findall(r"[a-zA-Z0-9-]+", clean_title)
                    if len(t) >= 2 or t.upper() in {"I", "II", "III", "IV", "V"}
                ]
                for b in books:
                    b_title = (b["title"] or "").lower()
                    b_author = str(b["authors_col"] or "").lower()
                    score = sum(2 for tok in title_tokens if tok in b_title) + sum(1 for tok in title_tokens if tok in b_author)
                    if clean_title and clean_title.lower() in b_title:
                        score += 5
                    if score > best_score:
                        best_score = score
                        best_book = dict(b)

            if not best_book or best_score < 2:
                return []

            book_id = best_book["book_id"]
            # 2. Score TOC nodes and parent_sections using reading_range + topic keywords.
            range_tokens = [
                t.lower()
                for t in re.findall(r"[a-zA-Z0-9]+(?:\.[0-9]+)*", f"{reading_range} {topic}")
                if len(t) >= 2 and t.lower() not in {"ch", "sec", "chapter", "section", "and", "the", "for", "of", "in"}
            ]
            toc_rows = conn.execute(
                "SELECT title, breadcrumb, page_start, page_end FROM toc_nodes WHERE book_id = ?",
                (book_id,),
            ).fetchall()
            scored_spans: list[tuple[int, int, int, str]] = []
            for r in toc_rows:
                hay = f"{r['title'] or ''} {r['breadcrumb'] or ''}".lower()
                sc = 0
                for tok in range_tokens:
                    if "." in tok:
                        if re.search(rf"(?<![0-9.]){re.escape(tok)}(?![0-9.])", hay):
                            sc += 3
                    elif tok in hay:
                        sc += 1
                if sc > 0:
                    p_lo = max(1, int(r["page_start"] or 1))
                    p_hi = max(p_lo, int(r["page_end"] or p_lo))
                    scored_spans.append((sc, p_lo, min(p_hi, p_lo + max_pages - 1), str(r["breadcrumb"] or r["title"] or "")))

            if not scored_spans:
                # Fall back to searching parent_sections text for range/topic tokens
                par_rows = conn.execute(
                    "SELECT page_start, page_end, markdown_text FROM parent_sections WHERE book_id = ?",
                    (book_id,),
                ).fetchall()
                for r in par_rows:
                    hay = (r["markdown_text"] or "")[:1500].lower()
                    sc = sum(1 for tok in range_tokens if tok in hay)
                    if sc > 0:
                        p_lo = max(1, int(r["page_start"] or 1))
                        p_hi = min(max(p_lo, int(r["page_end"] or p_lo)), p_lo + max_pages - 1)
                        scored_spans.append((sc, p_lo, p_hi, best_book["title"]))

            if not scored_spans:
                return []

            scored_spans.sort(key=lambda x: (-x[0], x[1]))
            # Merge top matching TOC spans up to max_pages total budget
            out_passages: list[dict[str, Any]] = []
            pages_budget = max_pages
            seen_ranges: list[tuple[int, int]] = []
            for top_sc, lo, hi, label in scored_spans[:4]:
                if pages_budget <= 0:
                    break
                if any(lo >= s_lo and hi <= s_hi for s_lo, s_hi in seen_ranges):
                    continue
                span_len = hi - lo + 1
                if span_len < min(4, pages_budget):
                    pad = (min(4, pages_budget) - span_len) // 2
                    lo = max(1, lo - pad)
                    hi = lo + min(pages_budget, span_len + 2 * pad) - 1
                elif span_len > pages_budget:
                    hi = lo + pages_budget - 1
                pages = self._get_expanded_pages(book_id, lo, hi)
                if not pages:
                    continue
                seen_ranges.append((lo, hi))
                pages_budget -= len(pages)
                md = "\n\n".join(
                    f"<!-- Book: {best_book['title']} | p.{p['page_num']} | {label} -->\n{p['markdown_text']}"
                    for p in pages
                )
                out_passages.append(
                    {
                        "book_id": book_id,
                        "book_title": best_book["title"],
                        "parent_id": f"{book_id}:toc:{lo}-{hi}",
                        "page_start": lo,
                        "page_end": hi,
                        "logit": float(top_sc),
                        "has_visuals": False,
                        "visual_blob_paths": [p["visual_blob_path"] for p in pages if p.get("visual_blob_path")],
                        "expanded_markdown": md,
                    }
                )
            return out_passages
        except sqlite3.Error as exc:
            _logger.warning("retrieve_book_range_passages failed: %s", exc)
            return []
        finally:
            conn.close()
