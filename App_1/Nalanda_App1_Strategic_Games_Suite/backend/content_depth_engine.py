"""Adaptive Content Depth Engine & Comprehensive Textbook Chapter Compendium Builder.

Determines the ideal study-book depth (word count, SQLite page budget, LanceDB vector top-K,
worked examples, derivation blocks, and practice problem counts) for any curriculum unit based
on its mastery tier, concept density, domain profile, and available SQLite/LanceDB textbook corpus.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import math
import re
import sqlite3
import time
from typing import Any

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
    section_word_budgets: dict[int, int] = field(default_factory=dict)
    rationale: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compute_ideal_content_budget(
    unit_ctx: dict[str, Any] | None,
    *,
    track: str = "math_drill",
    title: str = "",
    domain: str = "General",
    store: Any = None,
    rag: Any = None,
) -> ContentDepthBudget:
    """Algorithmically decide the ideal textbook depth and database retrieval budget for a unit."""
    ctx = unit_ctx or {}
    uid = str(ctx.get("unit_id") or "CUSTOM-UNIT").strip()
    eff_title = str(ctx.get("title") or ctx.get("unit_title_l5") or title or uid).strip()
    eff_domain = str(ctx.get("domain") or ctx.get("domain_l1") or domain or "General").strip()
    tier_raw = str(
        ctx.get("target_mastery_tier") or ctx.get("mastery_tier") or "Tier 3: Expert / Career Mastery"
    ).strip()
    benchmark = str(ctx.get("competency_benchmark") or "")
    reading_range = str(ctx.get("reading_range") or ctx.get("exact_reading_range") or "")
    purpose_link = str(ctx.get("purpose_link") or "")

    # 1. Measure concept density from title, subtopics, reading range, and competency benchmark
    combined_spec = f"{eff_title} ; {reading_range} ; {benchmark} ; {purpose_link}"
    clauses = [
        c.strip()
        for c in re.split(r"[,;&]|(?:\(\d+\))|(?:\b(?:and|plus|with)\b)", combined_spec)
        if len(c.strip()) >= 6
    ]
    concept_count = max(4, min(18, len(clauses)))

    # 2. Tier multiplier
    if "tier 3" in tier_raw.lower() or "expert" in tier_raw.lower():
        tier_mult = 1.35
    elif "tier 2" in tier_raw.lower() or "applied" in tier_raw.lower():
        tier_mult = 1.15
    else:
        tier_mult = 1.0

    # 3. Domain depth factor
    dom_low = eff_domain.lower()
    if any(k in dom_low for k in ("math", "quant", "econometrics", "game theory", "finance", "accounting")):
        domain_mult = 1.30
    elif any(k in dom_low for k in ("economics", "macro", "micro", "philosophy", "law")):
        domain_mult = 1.25
    else:
        domain_mult = 1.15

    # 4. Check available library corpus density in SQLite & LanceDB
    corpus_bonus = 1.0
    if rag is not None and hasattr(rag, "count_books_rows"):
        try:
            if rag.count_books_rows() > 10000:
                corpus_bonus = 1.20
        except Exception:
            pass

    complexity_score = round(min(10.0, 4.0 * tier_mult * domain_mult * corpus_bonus + (concept_count * 0.22)), 2)

    if track == "math_drill":
        base_min = int(round(3600 * tier_mult * (1.0 + 0.03 * concept_count)))
        ideal_min_words = max(3800, min(6800, base_min))
        ideal_target_words = int(round(ideal_min_words * 1.30))
        ideal_max_words = int(round(ideal_target_words * 1.35))
        sqlite_page_budget = max(24, min(48, 16 + concept_count * 2))
        lancedb_top_k = max(16, min(28, 12 + concept_count))
        lancedb_expand_margin = 4
        worked_examples_count = max(6, min(10, 4 + (concept_count // 3)))
        initial_exercises_count = max(6, min(10, 5 + (concept_count // 3)))
        min_display_math = max(16, min(32, 12 + concept_count))
        section_budgets = {
            1: int(round(ideal_target_words * 0.11)),  # Notation Ledger & First-Principles Intuition
            2: int(round(ideal_target_words * 0.12)),  # Visual, Geometric & Structural Mental Model
            3: int(round(ideal_target_words * 0.18)),  # Formal Definitions, Axioms & Core Theorems
            4: int(round(ideal_target_words * 0.22)),  # Full Step-by-Step Derivations & Proofs
            5: int(round(ideal_target_words * 0.12)),  # Hypothesis-Dropping Counterexamples & Traps
            6: int(round(ideal_target_words * 0.18)),  # Escalating Worked Examples (6-8 Full Solutions)
            7: int(round(ideal_target_words * 0.07)),  # Closed-Book Mastery Audit & Transfer Bridge
        }
    else:
        base_min = int(round(3200 * tier_mult * (1.0 + 0.03 * concept_count)))
        ideal_min_words = max(3400, min(6200, base_min))
        ideal_target_words = int(round(ideal_min_words * 1.30))
        ideal_max_words = int(round(ideal_target_words * 1.35))
        sqlite_page_budget = max(22, min(44, 14 + concept_count * 2))
        lancedb_top_k = max(16, min(26, 12 + concept_count))
        lancedb_expand_margin = 3
        worked_examples_count = max(4, min(8, 3 + (concept_count // 3)))
        initial_exercises_count = 0
        min_display_math = 0
        section_budgets = {
            1: int(round(ideal_target_words * 0.14)),  # Core Vocabulary, Ontology & Precision Distinctions
            2: int(round(ideal_target_words * 0.16)),  # The Central Conundrum & Binding Constraints
            3: int(round(ideal_target_words * 0.24)),  # Rival Schools, Primary Thinkers & Formal Schemas
            4: int(round(ideal_target_words * 0.22)),  # Empirical Base Rates, Historical Cases & Mechanisms
            5: int(round(ideal_target_words * 0.14)),  # Methodological Fault Lines & Failure Modes
            6: int(round(ideal_target_words * 0.10)),  # Unresolved Dialectic & Socratic Disputation Framing
        }

    rationale = (
        f"Adaptive Depth Engine selected a {ideal_target_words:,}-word textbook blueprint "
        f"(min {ideal_min_words:,} words, {sqlite_page_budget} SQLite textbook pages, "
        f"top-{lancedb_top_k} LanceDB vector chunks with ±{lancedb_expand_margin} page expansion, "
        f"{worked_examples_count} worked examples) based on {tier_raw}, {concept_count} distinct sub-concepts, "
        f"and complexity index {complexity_score}/10.0."
    )

    return ContentDepthBudget(
        unit_id=uid,
        title=eff_title,
        domain=eff_domain,
        track=track,
        mastery_tier=tier_raw,
        concept_count=concept_count,
        complexity_score=complexity_score,
        ideal_min_words=ideal_min_words,
        ideal_target_words=ideal_target_words,
        ideal_max_words=ideal_max_words,
        sqlite_page_budget=sqlite_page_budget,
        lancedb_top_k=lancedb_top_k,
        lancedb_expand_margin=lancedb_expand_margin,
        worked_examples_count=worked_examples_count,
        initial_exercises_count=initial_exercises_count,
        min_display_math_blocks=min_display_math,
        max_expansion_passes=3,
        section_word_budgets=section_budgets,
        rationale=rationale,
    )


def retrieve_deep_sqlite_textbook_compendium(
    sqlite_path: Any,
    *,
    title: str,
    domain: str,
    primary_resource_title: str = "",
    reading_range: str = "",
    page_budget: int = 28,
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
            # Query parent_sections matching the top 3 keywords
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

        for score, bid, btitle, p_lo, p_hi, heading in candidate_spans[:8]:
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
