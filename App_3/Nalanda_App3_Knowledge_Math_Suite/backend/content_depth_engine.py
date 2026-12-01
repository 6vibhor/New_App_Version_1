"""Upgraded Adaptive Content Depth Engine & Comprehensive Textbook Chapter Compendium Builder for 8,000-Word 70/30 Knowledge Packs.

Determines the ideal study-book depth (word count, 70% canonical theory / 30% live empirical collision ratio,
SQLite page budget, LanceDB vector top-K, worked examples, derivation blocks, collapsible proofs,
expandable post-mortem vignettes, inline self-checks, and practice problem counts) for any curriculum unit.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import re
import sqlite3
import time
from typing import Any, Literal

from backend.telemetry_engine import telemetry


@dataclass
class ContentDepthBudget:
    unit_id: str
    title: str
    domain: str
    track: str
    mastery_tier: str
    concept_count: int
    complexity_score: float
    ideal_min_words: int
    ideal_target_words: int
    ideal_max_words: int
    sqlite_page_budget: int
    lancedb_top_k: int
    lancedb_expand_margin: int
    worked_examples_count: int
    initial_exercises_count: int
    min_display_math_blocks: int
    max_expansion_passes: int
    canonical_theory_ratio: float = 0.70
    empirical_collision_ratio: float = 0.30
    live_delta_rag_min_sources: int = 4
    min_collapsible_proofs: int = 4
    min_expandable_vignettes: int = 3
    min_inline_self_checks: int = 6
    section_word_budgets: dict[int, int] = field(default_factory=dict)
    rationale: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compute_upgraded_content_budget(
    unit_ctx: dict[str, Any] | None,
    *,
    track: Literal["math_drill", "conundrum_spar", "master_conundrum_viva"] | str = "math_drill",
    title: str = "",
    domain: str = "Oxford PPE & Quantitative Economics",
    store: Any = None,
    rag: Any = None,
) -> ContentDepthBudget:
    """Compute the 8,000-word 70/30 canonical-theory + empirical-collision budget."""
    ctx = unit_ctx or {}
    uid = str(ctx.get("unit_id") or "NALANDA-APP3-UNIT").strip()
    eff_title = str(ctx.get("title") or ctx.get("unit_title_l5") or title or uid).strip()
    eff_domain = str(ctx.get("domain") or ctx.get("domain_l1") or domain or "Oxford PPE & Quantitative Economics").strip()
    tier_raw = str(
        ctx.get("target_mastery_tier") or ctx.get("mastery_tier") or "Tier 3: Oxford Tutorial & Olympic Mastery"
    ).strip()
    benchmark = str(ctx.get("competency_benchmark") or "")
    reading_range = str(ctx.get("reading_range") or ctx.get("exact_reading_range") or "")
    purpose_link = str(ctx.get("purpose_link") or "")

    combined_spec = f"{eff_title} ; {reading_range} ; {benchmark} ; {purpose_link}"
    clauses = [
        c.strip()
        for c in re.split(r"[,;&]|(?:\(\d+\))|(?:\b(?:and|plus|with|versus|vs)\b)", combined_spec)
        if len(c.strip()) >= 6
    ]
    concept_count = max(6, min(20, len(clauses)))

    tier_mult = (
        1.35
        if ("tier 3" in tier_raw.lower() or "oxford" in tier_raw.lower() or "expert" in tier_raw.lower())
        else 1.20
    )
    dom_low = eff_domain.lower()
    if any(
        k in dom_low
        for k in ("math", "quant", "game theory", "finance", "econometrics", "micro", "macro", "ppe", "epistemology")
    ):
        domain_mult = 1.32
    else:
        domain_mult = 1.22

    corpus_bonus = 1.15
    if rag is not None and hasattr(rag, "count_books_rows"):
        try:
            if rag.count_books_rows() > 10000:
                corpus_bonus = 1.25
        except Exception:
            pass

    complexity_score = round(min(10.0, 4.2 * tier_mult * domain_mult * corpus_bonus + (concept_count * 0.20)), 2)

    ideal_min_words = 6400
    ideal_target_words = max(7800, min(8800, int(round(5800 * tier_mult * (1.0 + 0.012 * concept_count)))))
    ideal_max_words = int(round(ideal_target_words * 1.22))

    sqlite_page_budget = max(36, min(64, 28 + concept_count * 2))
    lancedb_top_k = max(24, min(36, 18 + concept_count))
    lancedb_expand_margin = 4
    worked_examples_count = max(6, min(8, 5 + (concept_count // 5)))
    initial_exercises_count = 9 if track == "math_drill" else 6
    min_display_math = max(24, min(36, 18 + concept_count))

    # 8-Slot Progressive-Disclosure Section Word Budgets (Sums to ideal_target_words ~ 8,000w)
    # Slots 1-5 & 7 = ~70% Canonical Theory (5,600w); Slot 6 + empirical callouts = ~30% Live Collision (2,400w)
    section_budgets = {
        1: int(round(ideal_target_words * 0.11)),  # ~880w: Executive Digest, Notation Ledger & First-Principles Intuition
        2: int(round(ideal_target_words * 0.10)),  # ~800w: Visual, Geometric & Phase-Space Mental Models
        3: int(round(ideal_target_words * 0.14)),  # ~1,120w: Formal Definitions, Axioms & Canonical Theorems (70% Core)
        4: int(round(ideal_target_words * 0.18)),  # ~1,440w: Full Mathematical Derivations & Collapsible Proofs
        5: int(round(ideal_target_words * 0.10)),  # ~800w: Hypothesis-Dropping Counterexamples & Edge-Case Pathology
        6: int(round(ideal_target_words * 0.17)),  # ~1,360w: Live Empirical Collision Cases & Historical Failure Post-Mortems (30% Delta-RAG)
        7: int(round(ideal_target_words * 0.14)),  # ~1,120w: Escalating Worked Compendium (6-8 Multi-Tier Solutions)
        8: int(round(ideal_target_words * 0.06)),  # ~480w: Closed-Book Mastery Checklist & Inline Self-Check Verification
    }

    rationale = (
        f"Upgraded 70/30 Depth Engine allocated {ideal_target_words:,} target words "
        f"(hard floor {ideal_min_words:,}w; 70% Canonical Theory / 30% Delta-RAG Collision; "
        f"{sqlite_page_budget} SQLite pages; top-{lancedb_top_k} LanceDB chunks ±{lancedb_expand_margin}p; "
        f"{min_display_math} display math blocks; {worked_examples_count} worked examples; "
        f"complexity {complexity_score}/10.0)."
    )

    return ContentDepthBudget(
        unit_id=uid,
        title=eff_title,
        domain=eff_domain,
        track=str(track),
        mastery_tier=tier_raw,
        concept_count=concept_count,
        complexity_score=complexity_score,
        canonical_theory_ratio=0.70,
        empirical_collision_ratio=0.30,
        ideal_min_words=ideal_min_words,
        ideal_target_words=ideal_target_words,
        ideal_max_words=ideal_max_words,
        sqlite_page_budget=sqlite_page_budget,
        lancedb_top_k=lancedb_top_k,
        lancedb_expand_margin=lancedb_expand_margin,
        live_delta_rag_min_sources=4,
        worked_examples_count=worked_examples_count,
        initial_exercises_count=initial_exercises_count,
        min_display_math_blocks=min_display_math,
        min_collapsible_proofs=4,
        min_expandable_vignettes=3,
        min_inline_self_checks=6,
        max_expansion_passes=3,
        section_word_budgets=section_budgets,
        rationale=rationale,
    )


def compute_ideal_content_budget(
    unit_ctx: dict[str, Any] | None,
    *,
    track: str = "math_drill",
    title: str = "",
    domain: str = "General",
    store: Any = None,
    rag: Any = None,
) -> ContentDepthBudget:
    """Algorithmically decide the ideal 70/30 textbook depth and database retrieval budget for a unit."""
    return compute_upgraded_content_budget(
        unit_ctx,
        track=track,
        title=title,
        domain=domain,
        store=store,
        rag=rag,
    )


def retrieve_deep_sqlite_textbook_compendium(
    sqlite_path: Any,
    *,
    title: str,
    domain: str,
    primary_resource_title: str = "",
    reading_range: str = "",
    page_budget: int = 36,
) -> tuple[str, list[dict[str, Any]]]:
    """Pull deep, contiguous multi-page textbook passages directly from catalog.sqlite (pages, parent_sections, toc_nodes)."""
    from pathlib import Path

    db_file = Path(sqlite_path)
    if not db_file.is_file():
        return "", []

    t0 = time.monotonic()
    uri = f"{db_file.resolve().as_uri()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=8000")

    excerpts: list[str] = []
    sources_meta: list[dict[str, Any]] = []
    total_pages_fetched = 0
    total_bytes = 0

    try:
        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        if "books" not in tables or "pages" not in tables:
            return "", []

        raw_keywords = [
            w.lower()
            for w in re.findall(r"[A-Za-z0-9]{4,}", f"{title} {reading_range} {primary_resource_title}")
            if w.lower()
            not in {
                "chapter",
                "section",
                "sections",
                "openstax",
                "ncert",
                "class",
                "part",
                "book",
                "edition",
                "volume",
                "with",
                "from",
                "into",
                "that",
                "this",
            }
        ]
        keywords = list(dict.fromkeys(raw_keywords))[:10]
        if not keywords:
            return "", []

        # 1. Search toc_nodes and parent_sections for highest-scoring textbook chapters
        candidate_spans: list[tuple[int, str, str, int, int, str]] = []
        book_titles: dict[str, str] = {}
        for b in conn.execute("SELECT book_id, title FROM books").fetchall():
            book_titles[str(b["book_id"])] = str(b["title"] or b["book_id"])

        res_tokens = [
            w.lower()
            for w in re.findall(r"[A-Za-z0-9]{4,}", primary_resource_title)
            if len(w) >= 4
        ]

        if "toc_nodes" in tables:
            toc_rows = conn.execute(
                "SELECT book_id, title, breadcrumb, page_start, page_end FROM toc_nodes WHERE page_start IS NOT NULL"
            ).fetchall()
            for tr in toc_rows:
                bid = str(tr["book_id"])
                btitle = book_titles.get(bid, bid)
                hay = f"{btitle} {tr['title'] or ''} {tr['breadcrumb'] or ''}".lower()
                score = sum(3 for kw in keywords[:5] if kw in hay) + sum(1 for kw in keywords[5:] if kw in hay)
                if res_tokens and any(rt in btitle.lower() for rt in res_tokens):
                    score *= 2
                if score >= 4:
                    p_lo = max(1, int(tr["page_start"] or 1))
                    p_hi = max(p_lo, min(p_lo + 8, int(tr["page_end"] or p_lo)))
                    candidate_spans.append((score, bid, btitle, p_lo, p_hi, str(tr["breadcrumb"] or tr["title"] or "")))

        if len(candidate_spans) < 4 and "parent_sections" in tables:
            like_clauses = " OR ".join("LOWER(markdown_text) LIKE ?" for _ in keywords[:4])
            if like_clauses:
                params = [f"%{kw}%" for kw in keywords[:4]]
                p_rows = conn.execute(
                    f"SELECT book_id, section_heading, breadcrumb, page_start, page_end, markdown_text "
                    f"FROM parent_sections WHERE ({like_clauses}) LIMIT 40",
                    params,
                ).fetchall()
                for pr in p_rows:
                    bid = str(pr["book_id"])
                    btitle = book_titles.get(bid, bid)
                    hay = f"{btitle} {pr['section_heading'] or ''} {pr['breadcrumb'] or ''} {(pr['markdown_text'] or '')[:1200]}".lower()
                    score = sum(2 for kw in keywords if kw in hay)
                    if res_tokens and any(rt in btitle.lower() for rt in res_tokens):
                        score += 5
                    if score >= 3:
                        p_lo = max(1, int(pr["page_start"] or 1))
                        p_hi = max(p_lo, min(p_lo + 6, int(pr["page_end"] or p_lo)))
                        candidate_spans.append((score, bid, btitle, p_lo, p_hi, str(pr["section_heading"] or pr["breadcrumb"] or "")))

        candidate_spans.sort(key=lambda x: (-x[0], x[3]))
        seen_book_pages: set[tuple[str, int]] = set()

        for score, bid, btitle, p_lo, p_hi, heading in candidate_spans[:10]:
            if total_pages_fetched >= page_budget:
                break
            rem = page_budget - total_pages_fetched
            eff_hi = min(p_hi, p_lo + rem - 1)
            page_rows = conn.execute(
                "SELECT page_num, source_url, markdown_text FROM pages "
                "WHERE book_id = ? AND page_num BETWEEN ? AND ? ORDER BY page_num ASC",
                (bid, p_lo, eff_hi),
            ).fetchall()
            chunk_lines: list[str] = []
            added_p = 0
            src_url = ""
            for pr in page_rows:
                pnum = int(pr["page_num"] or p_lo)
                if (bid, pnum) in seen_book_pages:
                    continue
                md_p = str(pr["markdown_text"] or "").strip()
                if len(md_p) < 80:
                    continue
                seen_book_pages.add((bid, pnum))
                added_p += 1
                total_pages_fetched += 1
                b_len = len(md_p.encode("utf-8", errors="ignore"))
                total_bytes += b_len
                if not src_url and pr["source_url"]:
                    src_url = str(pr["source_url"])
                chunk_lines.append(f"#### [{btitle} — Page {pnum}{f' · {heading}' if heading else ''}]\n{md_p[:3800]}")
            if chunk_lines:
                excerpts.append("\n\n".join(chunk_lines))
                sources_meta.append(
                    {
                        "book_id": bid,
                        "book_title": btitle,
                        "heading": heading,
                        "page_start": p_lo,
                        "page_end": eff_hi,
                        "pages_count": added_p,
                        "url": src_url,
                    }
                )

        if total_pages_fetched > 0:
            telemetry.record_db_io(
                db_engine="sqlite",
                operation="deep_textbook_compendium_fetch",
                table_name="pages",
                bytes_in=128,
                bytes_out=total_bytes,
                rows_read=total_pages_fetched,
                pages_used=total_pages_fetched,
                latency_ms=(time.monotonic() - t0) * 1000.0,
                detail=f"Fetched {total_pages_fetched} textbook pages across {len(sources_meta)} spans for {title[:48]}",
            )
    except Exception:
        pass
    finally:
        conn.close()

    return "\n\n---\n\n".join(excerpts), sources_meta
