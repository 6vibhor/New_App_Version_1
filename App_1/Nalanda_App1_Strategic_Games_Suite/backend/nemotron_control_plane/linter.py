"""Buffer-Then-Emit tutor turn linter, blocklist guard, sentence-level anti-leakage, and 3-turn rolling drip detector."""

from __future__ import annotations

import re
import unicodedata
from typing import Awaitable, Callable, Sequence

import numpy as np

from backend.nemotron_control_plane.models import (
    LintResult,
    SealedConceptBlocklist,
)
from backend.nemotron_control_plane.nim_proxy import strip_think_tags

_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")
_QUOTED_SPAN_RE = re.compile(r'["“]([^"”]{4,240})["”]')
_INVISIBLE_CHARS_RE = re.compile(r"[\u200b\u200c\u200d\ufeff\u00ad]")

_SYCOPHANCY_OPENER_RE = re.compile(
    r"^\s*(?:great|good|excellent|sharp|fair|valid|brilliant|fantastic|insightful|"
    r"spot[- ]on|well said|well done|nailed it|love that|"
    r"you'?re\s+(?:right|absolutely right|correct)|you\s+make\s+a\s+good\s+point|"
    r"interesting\s+point|i\s+appreciate|"
    r"that'?s\s+a\s+(?:strong|solid|thoughtful))\b",
    re.IGNORECASE,
)
_SYCOPHANCY_INLINE_RE = re.compile(
    r"\b(great point|excellent|fantastic|insightful|well said|well done|nailed it|"
    r"love that|spot[- ]on|brilliant|you'?re\s+(?:absolutely\s+)?right|"
    r"you\s+make\s+a\s+good\s+point|good catch|nice job|interesting point)\b",
    re.IGNORECASE,
)

_META_LEAKAGE_RE = re.compile(
    r"\b("
    r"according[\s\-]+to[\s\-]+the[\s\-]+rubric|"
    r"sealed[\s\-]+rubric|"
    r"canonical[\s\-]+answer|"
    r"answer[\s\-]+key|"
    r"grading[\s\-]+rubric|"
    r"hidden[\s\-]+root[\s\-]+cause|"
    r"tutor[\s\-]+ammo"
    r")\b",
    re.IGNORECASE,
)

_PSEUDO_IMPERATIVE_RE = re.compile(
    r"(\b(?:can|could|would|will)\s+you\s+(?:please\s+)?(?:explain|list|tell|state|define|calculate|describe|summarize|give|walk\s+me\s+through)\b"
    r"|(?:^|[.!?;:\n]\s*(?:[-*•]\s*)?)(?:tell\s+me|explain\s+why|list\s+the|define\s+the|calculate\s+the|state\s+your)\b)",
    re.IGNORECASE,
)

_IMPERATIVE_LEAD_RE = re.compile(
    r"(?:^|[.!?;:\n]\s*(?:[-*•]\s*)?)(?:explain|specify|justify|quantify|reconcile|state|define|prove|list|compare|show|demonstrate|name|tell|calculate|describe|summarize)\b",
    re.IGNORECASE,
)

_COLON_BULLET_IMPERATIVE_RE = re.compile(
    r"(?:[:\n]\s*[-*•]\s*|:\s+)(?:explain|specify|justify|quantify|reconcile|state|define|prove|list|compare|show|demonstrate|name|tell|calculate|describe|summarize|give)\b",
    re.IGNORECASE,
)

_NUMERIC_FINGERPRINT_RE = re.compile(r"\b\d{2,}(?:\.\d+)?%?\b|\b\d+\.\d+%?\b|\b\d+%\b")
_PROPER_NOUN_PHRASE_RE = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b")
_ACRONYM_FINGERPRINT_RE = re.compile(r"\b[A-Z]{3,}\b")

_COMMON_ALLCAPS = frozenset(
    {
        "THE", "AND", "FOR", "NOT", "BUT", "YOU", "ARE", "ALL", "ANY", "CAN", "USE",
        "ONE", "TWO", "YES", "PDF", "URL", "API", "JSON", "HTTP", "HTTPS", "HTML",
        "NOTE", "TRUE", "FALSE", "NONE", "NULL", "PASS", "FAIL", "TODO", "IMPORTANT",
        "WARNING", "ERROR", "INFO", "MAX", "MIN", "AVG", "SUM", "OUT", "HOW", "WHY",
        "WHO", "WHAT", "WHEN", "WHERE", "WITH", "FROM", "THAT", "THIS", "MUST", "ONLY",
    }
)

_STOPWORDS = frozenset(
    {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
        "by", "from", "as", "is", "are", "was", "were", "be", "been", "being", "have", "has",
        "had", "do", "does", "did", "will", "would", "could", "should", "may", "might", "must",
        "that", "this", "these", "those", "it", "its", "they", "their", "them", "we", "our",
        "you", "your", "not", "no", "if", "then", "than", "so", "such", "into", "about",
    }
)

_VERDICT_ADJECTIVE_RE = re.compile(
    r"\b(?:unforeseeable|fatal|shortsighted|inevitable|naively|obviously)\b",
    re.IGNORECASE,
)
_CURRENCY_PREFIX_RE = re.compile(r"^[\$€£¥₹]+")
_TEXT_NUM_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9])(-?[\$€£¥₹]?-?(?:\d+(?:\.\d+)?|\.\d+)%?)")
_COMMA_BETWEEN_DIGITS_RE = re.compile(r"(?<=\d),(?=\d)")


def _strip_markdown(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text or "")
    text = re.sub(r"[*_`#>~]+", "", text)
    return text


def _normalize_nfkc_visible(text: str) -> str:
    s = unicodedata.normalize("NFKC", text or "")
    return _INVISIBLE_CHARS_RE.sub("", s)


def _normalize_ws(text: str) -> str:
    s = _normalize_nfkc_visible(text)
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", s.strip().lower())


def _count_words(text: str) -> int:
    return len(_WORD_RE.findall(_strip_markdown(text)))


def _tokens_lower(text: str) -> list[str]:
    return [w.lower() for w in _WORD_RE.findall(_strip_markdown(_normalize_nfkc_visible(text)))]


def _ngrams(tokens: list[str], n: int) -> set[str]:
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _extract_fingerprints(texts: Sequence[str]) -> tuple[set[str], set[str]]:
    nums: set[str] = set()
    propers: set[str] = set()
    for t in texts:
        vis = _normalize_nfkc_visible(t)
        vis_no_commas = _COMMA_BETWEEN_DIGITS_RE.sub("", vis)
        nums.update(_NUMERIC_FINGERPRINT_RE.findall(vis_no_commas))
        propers.update(p.lower() for p in _PROPER_NOUN_PHRASE_RE.findall(vis))
    return nums, propers


def _extract_acronyms(texts: Sequence[str]) -> set[str]:
    acronyms: set[str] = set()
    for t in texts:
        vis = _strip_markdown(_normalize_nfkc_visible(t))
        for tok in _ACRONYM_FINGERPRINT_RE.findall(vis):
            if tok not in _COMMON_ALLCAPS:
                acronyms.add(tok)
    return acronyms


def _build_atomic_term_regex(term: str) -> re.Pattern[str] | None:
    """Compile a boundary-aware regex supporting hyphen/space variants and simple plurals/inflections."""
    norm = _strip_markdown(_normalize_nfkc_visible(term)).strip().lower()
    if not norm:
        return None
    parts = [p for p in re.split(r"[\s\-]+", norm) if p]
    if not parts:
        return None
    escaped_parts = [re.escape(p) for p in parts[:-1]]
    last = parts[-1]
    if last.isalpha():
        if len(last) >= 5 and last.endswith("ies"):
            last_pat = f"{re.escape(last[:-3])}(?:y|ies|ied)"
        elif len(last) >= 4 and last.endswith("y") and last[-2] not in "aeiou":
            last_pat = f"{re.escape(last[:-1])}(?:y|ies|ied)"
        elif len(last) >= 4 and last.endswith("es") and last[-3] in "sxz":
            last_pat = f"{re.escape(last[:-2])}(?:es)?"
        elif len(last) >= 4 and last.endswith("s") and not last.endswith(("ss", "us", "is")):
            sing = last[:-1]
            if sing.endswith("e"):
                last_pat = f"{re.escape(sing[:-1])}(?:e|es|ed|ing)"
            else:
                last_pat = f"{re.escape(sing)}(?:s|es|ed|ing)?"
        elif len(last) >= 4 and last.endswith("e"):
            last_pat = f"{re.escape(last[:-1])}(?:e|es|ed|ing)"
        elif len(last) >= 4:
            last_pat = f"{re.escape(last)}(?:s|es|ed|ing)?"
        elif len(last) == 3:
            last_pat = f"{re.escape(last)}(?:s|es)?"
        else:
            last_pat = re.escape(last)
    else:
        last_pat = re.escape(last)
    escaped_parts.append(last_pat)
    pattern = r"[\s\-]+".join(escaped_parts)
    return re.compile(rf"(?<!\w){pattern}(?!\w)", re.IGNORECASE)


def _fmt_float(val: float) -> str:
    s = f"{val:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def _numeric_variants(token: str) -> set[str]:
    """Normalize currency/commas/leading signs and expand percentage <-> decimal equivalents."""
    t = _normalize_nfkc_visible(token).strip().lower()
    sign = ""
    if t.startswith("-"):
        sign = "-"
        t = t[1:].strip()
    t = _CURRENCY_PREFIX_RE.sub("", t).strip()
    if not sign and t.startswith("-"):
        sign = "-"
        t = t[1:].strip()
    t = _COMMA_BETWEEN_DIGITS_RE.sub("", t).replace(",", "")
    if not t:
        return set()
    t = f"{sign}{t}"
    variants: set[str] = {t}
    if t.endswith("%"):
        try:
            val = float(t[:-1])
        except ValueError:
            return variants
        variants.add(f"{_fmt_float(val)}%")
        dec = val / 100.0
        # Avoid mapping whole multiples of 100% (like 100% -> 1) that cause prose false positives
        if 0.0 < abs(dec) < 1.0 or (abs(val) % 100.0 != 0.0 and abs(val) > 0.0):
            variants.add(_fmt_float(dec))
    else:
        try:
            val = float(t)
        except ValueError:
            return variants
        variants.add(_fmt_float(val))
        if 0.0 < abs(val) < 1.0:
            variants.add(f"{_fmt_float(val * 100.0)}%")
    return variants


def _extract_numeric_variant_set(low_text: str) -> set[str]:
    no_commas = _COMMA_BETWEEN_DIGITS_RE.sub("", low_text)
    variants: set[str] = set()
    for tok in _TEXT_NUM_TOKEN_RE.findall(no_commas):
        variants.update(_numeric_variants(tok))
    return variants


def check_sealed_blocklist(
    text: str,
    blocklist: SealedConceptBlocklist | None,
    *,
    check_meta_leak: bool = True,
) -> list[str]:
    """Detect any leaked atomic rubric concepts, numeric tokens, canonical expressions, or meta-leakage."""
    hits: list[str] = []
    low = _strip_markdown(_normalize_nfkc_visible(text)).lower()

    if check_meta_leak and _META_LEAKAGE_RE.search(low):
        hits.append("meta_leakage_detected")

    if not blocklist:
        return hits

    for term in blocklist.atomic_terms:
        pat = _build_atomic_term_regex(term)
        if pat is not None and pat.search(low):
            hits.append(f"blocklist_term:{term}")

    text_num_variants = _extract_numeric_variant_set(low)
    for num in blocklist.numeric_tokens:
        target_variants = _numeric_variants(num)
        if target_variants and (target_variants & text_num_variants):
            hits.append(f"blocklist_numeric:{num}")

    compact = re.sub(r"\s+", "", low)
    for expr in blocklist.canonical_expressions:
        e = re.sub(r"\s+", "", _strip_markdown(_normalize_nfkc_visible(expr)).strip().lower())
        if e and e in compact:
            hits.append(f"blocklist_expr:{expr}")

    return hits


def _check_corpus_leakage(
    cleaned: str,
    plain_clean: str,
    forbidden_corpus: Sequence[str],
    allowed_corpus: Sequence[str],
) -> list[str]:
    """Check 4-gram, sentence-Jaccard, and numeric/proper-noun/acronym fingerprint leakage."""
    valid_forbidden = [t for t in forbidden_corpus if t and t.strip()]
    if not valid_forbidden:
        return []

    reasons: list[str] = []
    valid_allowed = [t for t in allowed_corpus if t and t.strip()]

    allowed_4grams: set[str] = set()
    allowed_sentence_sets: list[set[str]] = []
    for a_doc in valid_allowed:
        a_tokens = _tokens_lower(a_doc)
        allowed_4grams.update(_ngrams(a_tokens, 4))
        for a_sent in re.split(r"(?<=[.!?])\s+|\n+", _strip_markdown(_normalize_nfkc_visible(a_doc))):
            a_set = {t for t in _tokens_lower(a_sent) if t not in _STOPWORDS}
            if len(a_set) >= 3:
                allowed_sentence_sets.append(a_set)

    cand_tokens = _tokens_lower(cleaned)
    cand_4grams = _ngrams(cand_tokens, 4) - allowed_4grams
    cand_sentences = [
        {t for t in _tokens_lower(cs) if t not in _STOPWORDS}
        for cs in re.split(r"(?<=[.!?])\s+|\n+", plain_clean)
        if cs.strip()
    ]
    # Drop candidate sentence only when it is a near-exact echo of an allowed sentence (Jaccard >= 0.75)
    filtered_cand_sentences = [
        cs
        for cs in cand_sentences
        if cs
        and not any(
            (len(cs & a_set) / len(cs | a_set) >= 0.75)
            for a_set in allowed_sentence_sets
        )
    ]
    cand_content_set = {t for cs in filtered_cand_sentences for t in cs}

    leak_ngram_hit = False
    leak_jaccard_hit = False
    for f_doc in valid_forbidden:
        f_tokens = _tokens_lower(f_doc)
        forb_4grams = _ngrams(f_tokens, 4) - allowed_4grams
        if not leak_ngram_hit and (cand_4grams & forb_4grams):
            reasons.append("leak_ngram_detected")
            leak_ngram_hit = True
        if not leak_jaccard_hit:
            for sent in re.split(r"(?<=[.!?])\s+|\n+", f_doc):
                s_set = {t for t in _tokens_lower(sent) if t not in _STOPWORDS}
                if len(s_set) < 4:
                    continue
                # Skip forbidden sentences already present in allowed context
                if any(
                    (len(a_set & s_set) / len(a_set | s_set) >= 0.75 or len(a_set & s_set) / len(s_set) >= 0.80)
                    for a_set in allowed_sentence_sets
                ):
                    continue
                containment = len(cand_content_set & s_set) / len(s_set) if cand_content_set else 0.0
                max_sent_jacc = max(
                    (
                        (len(cs & s_set) / len(cs | s_set)) if (cs | s_set) else 0.0
                        for cs in filtered_cand_sentences
                    ),
                    default=0.0,
                )
                if max_sent_jacc >= 0.35 or containment >= 0.60:
                    reasons.append(f"leak_jaccard_detected:{max_sent_jacc:.2f}/{containment:.2f}")
                    leak_jaccard_hit = True
                    break

    allowed_nums, allowed_propers = _extract_fingerprints(valid_allowed)
    forb_nums, forb_propers = _extract_fingerprints(valid_forbidden)
    excl_nums = forb_nums - allowed_nums
    excl_propers = forb_propers - allowed_propers
    cand_nums, cand_propers = _extract_fingerprints([cleaned])

    allowed_acronyms = _extract_acronyms(valid_allowed)
    forb_acronyms = _extract_acronyms(valid_forbidden)
    excl_acronyms = forb_acronyms - allowed_acronyms
    cand_acronyms = _extract_acronyms([cleaned])

    if (
        len(cand_nums & excl_nums) >= 1
        or len(cand_propers & excl_propers) >= 2
        or len(cand_acronyms & excl_acronyms) >= 1
    ):
        reasons.append("leak_fingerprint_detected")

    return reasons


def lint_zero_leak(
    text: str,
    *,
    blocklist: SealedConceptBlocklist | None = None,
    sealed_texts: Sequence[str] = (),
    allowed_texts: Sequence[str] = (),
    check_meta_leak: bool = True,
) -> tuple[bool, list[str]]:
    """Authoritative cross-track zero-leak guard for Track 2, Track 3 (puzzles), Track 4 (cases), and Track 5."""
    cleaned = strip_think_tags(text or "")
    if not cleaned:
        return True, []
    plain_clean = _strip_markdown(_normalize_nfkc_visible(cleaned))
    reasons: list[str] = []
    reasons.extend(check_sealed_blocklist(cleaned, blocklist, check_meta_leak=check_meta_leak))
    reasons.extend(_check_corpus_leakage(cleaned, plain_clean, sealed_texts, allowed_texts))
    return len(reasons) == 0, reasons


def redact_leaked_terms(text: str, blocklist: SealedConceptBlocklist | None = None) -> str:
    """Redact any leaked blocklist terms, numeric tokens, canonical expressions, and meta-leakage phrases."""
    out = _normalize_nfkc_visible(text or "")
    out = _META_LEAKAGE_RE.sub("[REDACTED]", out)
    if not blocklist:
        return out

    for expr in sorted(blocklist.canonical_expressions, key=len, reverse=True):
        e_norm = _normalize_nfkc_visible(expr).strip()
        if not e_norm:
            continue
        tokens = re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", e_norm)
        if tokens:
            out = re.sub(r"\s*".join(re.escape(tok) for tok in tokens), "[REDACTED]", out, flags=re.IGNORECASE)

    for term in sorted(blocklist.atomic_terms, key=len, reverse=True):
        pat = _build_atomic_term_regex(term)
        if pat is not None:
            out = pat.sub("[REDACTED]", out)

    if blocklist.numeric_tokens:
        target_variants: set[str] = set()
        for num in blocklist.numeric_tokens:
            target_variants.update(_numeric_variants(num))
        if target_variants:
            def _redact_num(m: re.Match[str]) -> str:
                raw_tok = m.group(0)
                if _numeric_variants(raw_tok) & target_variants:
                    return "[REDACTED]"
                return raw_tok

            out = re.sub(
                r"(?<![A-Za-z0-9])-?[\$€£¥₹]?-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?|(?<![A-Za-z0-9])-?[\$€£¥₹]?-?\.\d+%?",
                _redact_num,
                out,
            )

    return out


def check_rolling_drip(
    rolling_embeddings: list[list[float]],
    rubric_embeddings: list[list[float]],
    *,
    threshold: float = 0.82,
) -> bool:
    """Return True if 3-turn rolling tutor embeddings or a single-turn spike leak toward any sealed rubric vector."""
    if not rolling_embeddings or not rubric_embeddings:
        return False
    window = rolling_embeddings[-3:]
    raw_turn_vecs = []
    for v in window:
        if not v:
            continue
        arr = np.asarray(v, dtype=np.float32)
        if arr.ndim == 1 and arr.size > 0:
            raw_turn_vecs.append(arr)
    if not raw_turn_vecs:
        return False

    ref_dim = raw_turn_vecs[-1].shape[0]
    turn_vecs = [tv for tv in raw_turn_vecs if tv.shape[0] == ref_dim]

    rubric_vecs = []
    for v in rubric_embeddings:
        if not v:
            continue
        arr = np.asarray(v, dtype=np.float32)
        if arr.ndim == 1 and arr.shape[0] == ref_dim:
            rn = float(np.linalg.norm(arr))
            if rn > 1e-8:
                rubric_vecs.append(arr / rn)

    if not turn_vecs or not rubric_vecs:
        return False

    unit_turn_vecs = []
    for tv in turn_vecs:
        tn = float(np.linalg.norm(tv))
        if tn > 1e-8:
            unit_turn_vecs.append(tv / tn)
    if not unit_turn_vecs:
        return False

    # Check severe single-turn semantic leak spike
    single_turn_threshold = max(threshold + 0.06, 0.88)
    for tv_unit in unit_turn_vecs:
        for rv_unit in rubric_vecs:
            if float(np.dot(tv_unit, rv_unit)) >= single_turn_threshold:
                return True

    mean_vec = np.mean(unit_turn_vecs, axis=0)
    mean_norm = float(np.linalg.norm(mean_vec))
    if mean_norm <= 1e-8:
        return False
    mean_unit = mean_vec / mean_norm

    for rv_unit in rubric_vecs:
        if float(np.dot(mean_unit, rv_unit)) >= threshold:
            return True
    return False


def lint_tutor_turn(
    raw_text: str,
    blocklist: SealedConceptBlocklist | None = None,
    *,
    learner_msg: str = "",
    is_opening_turn: bool = False,
    rolling_embeddings: list[list[float]] | None = None,
    rubric_embeddings: list[list[float]] | None = None,
    allowed_ammo_text: str = "",
    unused_ammo_texts: Sequence[str] = (),
    sealed_rubric_texts: Sequence[str] = (),
    brief_text: str = "",
    min_words: int = 60,
    max_words: int = 140,
    check_verdict_adjectives: bool = False,
    allow_guiding_explanation: bool = False,
) -> LintResult:
    """Buffer-Then-Emit deterministic lint gate for Socratic tutor responses."""
    cleaned = strip_think_tags(raw_text)
    reasons: list[str] = []

    if not cleaned:
        return LintResult(passed=False, reasons=["empty_output"], word_count=0, question_count=0, cleaned_text="")

    plain_clean = _strip_markdown(_normalize_nfkc_visible(cleaned))
    wc = len(cleaned.split())

    eff_min_words = 10 if allow_guiding_explanation and min_words == 60 else min_words
    if wc < eff_min_words or wc > max_words:
        reasons.append(f"word_count_out_of_bounds:{wc}")

    # Verbatim quote anchor check + exact '?' masking inside verified quotes
    norm_learner = _normalize_ws(learner_msg)
    l_words = _tokens_lower(learner_msg)
    quoted_spans = list(_QUOTED_SPAN_RE.finditer(cleaned))
    verified_quote_spans: list[tuple[int, int, bool]] = []

    for m in quoted_spans:
        span_raw = m.group(1).strip()
        span_norm_full = _normalize_ws(span_raw)
        span_norm_trimmed = span_norm_full.rstrip(".,;:!?")
        if span_norm_trimmed and span_norm_trimmed in norm_learner:
            # Only mask '?' inside this quote if the EXACT span INCLUDING '?' exists in norm_learner
            exact_q_in_user = span_norm_full in norm_learner
            verified_quote_spans.append((m.start(), m.end(), exact_q_in_user))

    # Only flag paraphrased quotes when preceded by learner-attribution verbs (e.g. you said/wrote/claimed "...")
    _ATTRIB_RE = re.compile(r"\b(?:you\s+(?:said|wrote|claimed|argued|stated)|your\s+(?:claim|phrase|words?))\s*$", re.IGNORECASE)
    attributed_unverified = any(
        _ATTRIB_RE.search(cleaned[max(0, m.start() - 40) : m.start()])
        for m in quoted_spans
        if not any(s == m.start() and e == m.end() for s, e, _ in verified_quote_spans)
    )

    def _has_safe_verbatim_window() -> bool:
        if not blocklist:
            return True
        for seg in re.split(r'["“”\n.!?;]+', learner_msg or ""):
            seg_words = seg.strip().split()
            if not seg_words:
                continue
            for win_len in range(1, min(8, len(seg_words)) + 1):
                for start_i in range(len(seg_words) - win_len + 1):
                    win = " ".join(seg_words[start_i : start_i + win_len]).strip()
                    w_norm = _normalize_ws(win).rstrip(".,;:!?")
                    if len(w_norm) >= 4 and w_norm in norm_learner and not check_sealed_blocklist(win, blocklist, check_meta_leak=False):
                        return True
        return False

    if attributed_unverified:
        reasons.append("paraphrased_quote_detected")
    elif not is_opening_turn and len(l_words) >= 4 and not verified_quote_spans:
        if _has_safe_verbatim_window():
            reasons.append("missing_verbatim_anchor")

    # Mask '?' ONLY inside verified verbatim quotes whose '?' also appeared in learner_msg
    masked = list(cleaned)
    for start, end, exact_q_in_user in verified_quote_spans:
        if exact_q_in_user:
            for idx in range(start, end):
                masked[idx] = " "
    raw_outside_quotes = "".join(masked)
    text_outside_quotes = _strip_markdown(raw_outside_quotes)
    qc = text_outside_quotes.count("?")

    if qc > 1:
        reasons.append(f"too_many_questions:{qc}")

    # Bold/markdown sycophancy check (runs on markdown-stripped text)
    if _SYCOPHANCY_OPENER_RE.search(plain_clean) or _SYCOPHANCY_INLINE_RE.search(plain_clean):
        reasons.append("sycophancy_detected")

    if check_verdict_adjectives and _VERDICT_ADJECTIVE_RE.search(plain_clean):
        reasons.append("verdict_adjective_detected")

    # Imperative & bullet/colon pseudo-question check
    if not allow_guiding_explanation:
        imp_matches = _IMPERATIVE_LEAD_RE.findall(text_outside_quotes)
        if (
            _PSEUDO_IMPERATIVE_RE.search(text_outside_quotes)
            or _COLON_BULLET_IMPERATIVE_RE.search(raw_outside_quotes)
            or (qc == 1 and len(imp_matches) >= 2)
            or len(imp_matches) >= 3
        ):
            reasons.append("pseudo_question_imperative")

    # Sealed blocklist + meta-leakage
    reasons.extend(check_sealed_blocklist(cleaned, blocklist))

    # Multi-layer anti-leakage against sealed_rubric_texts + unused_ammo_texts (subtracting allowed context)
    forbidden_corpus = [t for t in list(sealed_rubric_texts) + list(unused_ammo_texts) if t and t.strip()]
    if forbidden_corpus:
        reasons.extend(
            _check_corpus_leakage(
                cleaned,
                plain_clean,
                forbidden_corpus,
                [brief_text, learner_msg, allowed_ammo_text],
            )
        )

    # 3-turn rolling drip + single-turn spike
    if rolling_embeddings and rubric_embeddings and check_rolling_drip(rolling_embeddings, rubric_embeddings):
        reasons.append("rolling_3turn_drip_leakage")

    return LintResult(
        passed=len(reasons) == 0,
        reasons=reasons,
        word_count=wc,
        question_count=qc,
        cleaned_text=cleaned,
    )


def build_deterministic_fallback(
    learner_msg: str,
    directive: str = "",
    *,
    blocklist: SealedConceptBlocklist | None = None,
    min_words: int = 60,
    max_words: int = 140,
) -> str:
    """Safe fallback guaranteed to pass lint (verbatim anchor, word bounds, zero blocklist leaks)."""
    norm_learner = _normalize_ws(learner_msg)

    def _is_safe_anchor(candidate: str) -> bool:
        c_norm = _normalize_ws(candidate).rstrip(".,;:!?")
        if len(c_norm) < 4 or c_norm not in norm_learner:
            return False
        if "?" in candidate and _normalize_ws(candidate) not in norm_learner:
            return False
        if check_sealed_blocklist(candidate, blocklist):
            return False
        return True

    quote_free_segments = [
        seg.strip()
        for seg in re.split(r'["“”\n.!?;]+', learner_msg or "")
        if 4 <= _count_words(seg) <= 15 and _is_safe_anchor(seg.strip())
    ]

    anchor: str | None = None
    if quote_free_segments:
        anchor = min(quote_free_segments, key=_count_words)
    else:
        # Slide contiguous word windows across quote-free segments to find a blocklist-free verbatim anchor
        for seg in re.split(r'["“”\n.!?;]+', learner_msg or ""):
            seg_words = seg.strip().split()
            if not seg_words:
                continue
            for win_len in (min(8, len(seg_words)), 5, 4, 3, 2, 1):
                if win_len > len(seg_words) or win_len < 1:
                    continue
                for start_i in range(len(seg_words) - win_len + 1):
                    window = " ".join(seg_words[start_i : start_i + win_len]).strip()
                    if _is_safe_anchor(window):
                        anchor = window
                        break
                if anchor is not None:
                    break
            if anchor is not None:
                break

    if anchor:
        lead = f'Vibhor, you wrote "{anchor}" without isolating the binding constraint that makes that causal link hold'
    else:
        lead = "Vibhor, your last response asserted a conclusion without isolating the binding constraint that makes the causal link hold"

    clean_dir = re.sub(r"[?]+", ".", (directive or "").strip())
    if (
        clean_dir
        and not _PSEUDO_IMPERATIVE_RE.search(clean_dir)
        and not _IMPERATIVE_LEAD_RE.search(clean_dir)
        and not _SYCOPHANCY_INLINE_RE.search(clean_dir)
        and not _SYCOPHANCY_OPENER_RE.search(clean_dir)
        and not check_sealed_blocklist(clean_dir, blocklist)
    ):
        dir_clause = f" {clean_dir.rstrip('.')}."
    else:
        dir_clause = ""

    question = "Which single observable threshold, direction, and time horizon would force you to abandon this claim?"
    preamble = (
        f"{lead} under scrutiny. "
        "An assertion without a mechanism is merely a wish when competing empirical evidence "
        "points to a binding constraint in the transmission channel. "
        "Your claim must connect an explicit premise to a concrete outcome and name which competing objective is sacrificed."
        f"{dir_clause}"
    )

    # Redact any accidental blocklist collision in the static scaffolding
    if check_sealed_blocklist(preamble, blocklist):
        preamble = redact_leaked_terms(preamble, blocklist)
    if check_sealed_blocklist(question, blocklist):
        question = "Which single observable threshold and time horizon would force a full revision of your model?"

    q_words = question.split()
    effective_max = max(min_words, max_words)
    max_pre = max(1, min(effective_max - len(q_words), effective_max - 1))
    pre_words = preamble.split()[:max_pre]

    # Pad cleanly if caller requested a higher min_words floor
    pad_sentences = [
        "Hold the active premise steady and trace how incentives shift across each intermediate actor.",
        "Every causal step requires an explicit denominator and a clear boundary condition under stress.",
        "Without a concrete falsifier, competing explanations remain observationally equivalent across regimes.",
    ]
    pad_idx = 0
    while len(pre_words) + len(q_words) < min_words and pad_idx < len(pad_sentences):
        extra = pad_sentences[pad_idx]
        if not check_sealed_blocklist(extra, blocklist):
            pre_words.extend(extra.split())
        pad_idx += 1

    pre_words = pre_words[:max_pre]
    return " ".join(pre_words + q_words)


async def run_with_bounded_retry(
    generate_fn: Callable[[str | None], Awaitable[str]],
    *,
    learner_msg: str,
    is_opening_turn: bool = False,
    blocklist: SealedConceptBlocklist | None = None,
    rolling_embeddings: list[list[float]] | None = None,
    rubric_embeddings: list[list[float]] | None = None,
    allowed_ammo_text: str = "",
    unused_ammo_texts: Sequence[str] = (),
    sealed_rubric_texts: Sequence[str] = (),
    brief_text: str = "",
    min_words: int = 60,
    max_words: int = 140,
    max_retries: int = 2,
    fallback_directive: str = "",
    allow_guiding_explanation: bool = False,
) -> tuple[str, int, bool]:
    """Buffer-Then-Emit: buffer full response, lint, retry up to max_retries, else deterministic fallback."""
    feedback: str | None = None
    attempts = 0
    for attempt in range(max_retries + 1):
        attempts = attempt + 1
        try:
            raw = await generate_fn(feedback)
        except Exception as exc:
            feedback = f"Generation error ({type(exc).__name__}); retry strictly within contract."
            continue
        res = lint_tutor_turn(
            raw,
            learner_msg=learner_msg,
            is_opening_turn=is_opening_turn,
            blocklist=blocklist,
            rolling_embeddings=rolling_embeddings,
            rubric_embeddings=rubric_embeddings,
            allowed_ammo_text=allowed_ammo_text,
            unused_ammo_texts=unused_ammo_texts,
            sealed_rubric_texts=sealed_rubric_texts,
            brief_text=brief_text,
            min_words=min_words,
            max_words=max_words,
            allow_guiding_explanation=allow_guiding_explanation,
        )
        if res.passed:
            return res.cleaned_text, attempts, False
        feedback = (
            f"Previous draft failed lint ({', '.join(res.reasons)}). "
            f"Rewrite strictly {min_words}-{max_words} words, <= 1 question mark, verbatim learner quote, zero praise, zero imperatives, zero sealed terms."
        )

    return (
        build_deterministic_fallback(
            learner_msg,
            fallback_directive,
            blocklist=blocklist,
            min_words=min_words,
            max_words=max_words,
        ),
        attempts,
        True,
    )
