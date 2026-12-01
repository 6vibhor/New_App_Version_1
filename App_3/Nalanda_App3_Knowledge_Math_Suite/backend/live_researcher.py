"""Domain-Agnostic Live Researcher: Bolt E4B recon, tiered OA trust scoring, Tavily failover, SSRF-proof fetcher, paywall detection, and multi-chunking."""

from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import weakref
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal
from urllib.parse import quote_plus, urljoin, urlparse

import httpx
try:
    import trafilatura
except ImportError:
    class _TrafilaturaFallback:
        @staticmethod
        def extract(html_str: str, **kwargs: Any) -> str:
            cleaned = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html_str or "")
            cleaned = re.sub(r"(?s)<[^>]+>", " ", cleaned)
            return re.sub(r"\s+", " ", cleaned).strip()
    trafilatura = _TrafilaturaFallback()  # type: ignore[assignment]

from backend.config import settings
from backend.telemetry_engine import telemetry
from backend.nemotron_control_plane.nim_proxy import parse_llm_json
from backend.nemotron_control_plane.router import ModelRouter
from backend.rag_store import BookRAGStore

SourceTier = Literal[
    "tier1_primary",
    "tier2_working_paper",
    "tier3_secondary_or_paywalled",
]

_CGNAT_NET = ipaddress.ip_network("100.64.0.0/10")
_MAX_HTML_BYTES = 15 * 1024 * 1024
_MAX_PDF_BYTES = 25 * 1024 * 1024

_TIER1_PRIMARY_TLDS: tuple[str, ...] = (
    ".gov",
    ".gov.in",
    ".gov.uk",
    ".gov.au",
    ".gov.ca",
    ".gov.sg",
    ".europa.eu",
    ".edu",
    ".ac.uk",
    ".ac.in",
    ".edu.au",
    ".int",
)

_TIER1_PRIMARY_DOMAINS: frozenset[str] = frozenset({
    # Central banks & multilateral institutions
    "federalreserve.gov",
    "ecb.europa.eu",
    "bankofengland.co.uk",
    "rbi.org.in",
    "boj.or.jp",
    "bis.org",
    "imf.org",
    "worldbank.org",
    "oecd.org",
    "wto.org",
    "who.int",
    "un.org",
    "unctad.org",
    "ilo.org",
    "fao.org",
    "iea.org",
    "ipcc.ch",
    # Courts, statutes, regulatory filings & official statistics
    "supremecourt.gov",
    "uscourts.gov",
    "courtlistener.com",
    "curia.europa.eu",
    "echr.coe.int",
    "icj-cij.org",
    "sci.gov.in",
    "indiankanoon.org",
    "legislation.gov.uk",
    "congress.gov",
    "prsindia.org",
    "sec.gov",
    "ftc.gov",
    "justice.gov",
    "cbo.gov",
    "gao.gov",
    "bls.gov",
    "bea.gov",
    "census.gov",
    "stlouisfed.org",
    "mospi.gov.in",
    # Tier-1 policy think tanks & open-access academic references (Blueprint 06)
    "cepr.org",
    "voxeu.org",
    "brookings.edu",
    "piie.com",
    "chathamhouse.org",
    "cfr.org",
    "carnegieendowment.org",
    "ideasforindia.in",
    "lawfaremedia.org",
    "lawfareblog.com",
    "plato.stanford.edu",
    "iep.utm.edu",
    "libertyfund.org",
    "core-econ.org",
    "perseus.tufts.edu",
    "gutenberg.org",
    "ourworldindata.org",
    # Peer-reviewed primary science & wire services
    "nature.com",
    "science.org",
    "thelancet.com",
    "nejm.org",
    "bmj.com",
    "pnas.org",
    "ncbi.nlm.nih.gov",
    "reuters.com",
    "apnews.com",
})

_TIER2_WORKING_PAPER_DOMAINS: frozenset[str] = frozenset({
    "nber.org",
    "arxiv.org",
    "ssrn.com",
    "repec.org",
    "econstor.eu",
    "iza.org",
    "crossref.org",
    "doi.org",
    "biorxiv.org",
    "medrxiv.org",
    "osf.io",
    "hal.science",
    "zenodo.org",
    "openreview.net",
    "semanticscholar.org",
})

_SECONDARY_EXPLAINER_DOMAINS: frozenset[str] = frozenset({
    "wikipedia.org",
    "investopedia.com",
    "britannica.com",
    "medium.com",
    "substack.com",
    "quora.com",
    "reddit.com",
    "forbes.com",
    "businessinsider.com",
    "cnbc.com",
    "vox.com",
    "theconversation.com",
})

_KNOWN_PAYWALL_DOMAINS: frozenset[str] = frozenset({
    "ft.com",
    "wsj.com",
    "economist.com",
    "bloomberg.com",
    "nytimes.com",
    "washingtonpost.com",
    "barrons.com",
    "thetimes.co.uk",
    "telegraph.co.uk",
    "hbr.org",
    "foreignaffairs.com",
    "theinformation.com",
    "stratechery.com",
})

_PAYWALL_MARKERS: tuple[str, ...] = (
    "subscribe to continue reading",
    "subscribe to read",
    "sign in to read",
    "log in to read",
    "create a free account to continue",
    "create an account to read",
    "already a subscriber",
    "become a subscriber",
    "unlock this article",
    "start your free trial",
    "register to continue reading",
    "you have reached your article limit",
    "this article is for subscribers only",
    "purchase this article",
    "institutional access required",
    "buy this article",
    "read the full article by subscribing",
    "continue reading with a subscription",
)

_SEO_SLOP_MARKERS: tuple[str, ...] = (
    "top 10 ways",
    "click here to subscribe",
    "sponsored post",
    "affiliate link",
    "best deals",
    "you won't believe",
    "click here to buy",
    "promo code",
    "limited time offer",
    "shocking truth",
)

_CANONICAL_QUERY_ANGLES: tuple[str, str, str] = (
    "primary_proposal",
    "dissenting_critique",
    "empirical_base_rates",
)

_UPGRADED_COLLISION_ANGLES: tuple[str, str, str, str] = (
    "canonical_foundation",
    "empirical_collision_case",
    "historical_failure_postmortem",
    "dissenting_base_rate_audit",
)

UPGRADED_RECON_EPISTEMOLOGY_PROMPT = r"""You are a Principal Oxford PPE & Quantitative Finance Research Strategist classifying a curriculum unit's epistemic architecture and designing 4 orthogonal Delta-RAG reconnaissance queries for Tavily, Crossref, arXiv, and primary institutional feeds.

### Target Unit
- **Topic / Unit Title:** {topic}
- **Curriculum Domain:** {domain}
- **Canonical Theory Anchor (70% Base):** {canonical_anchor}

### Epistemology Classification
Select the single best-fitting `epistemology_class` from these five exact categories:
- `empirical_policy`: macro/microeconomic policy, monetary/fiscal regimes, regulatory design, welfare economics, or development interventions adjudicated by natural experiments, DiD/IV econometrics, and longitudinal base rates.
- `theoretical_formal`: mathematical economics, game theory, mechanism design, decision theory, formal epistemology, or asset-pricing models adjudicated by axiomatic derivation, fixed-point theorems, and boundary counterexamples.
- `historical_institutional`: political economy, constitutional statecraft, sovereign debt crises, central banking history, or institutional collapse adjudicated by primary archival records, treaties, and structural post-mortems.
- `market_microstructure`: corporate finance, capital structure, derivatives, liquidity crises, clearinghouse mechanics, or industrial organization adjudicated by SEC/regulatory filings, balance-sheet identities, and order-book dynamics.
- `philosophical_normative`: analytic epistemology, social choice theory (Arrow/Sen), distributive justice, Bayesian vs. frequentist inference, or deontic logic adjudicated by formal impossibility theorems and normative counter-models.

### 4 Required Delta-RAG Collision Angles (30% Live Empirical Leg)
Construct four concrete, high-precision open-access search strings avoiding generic textbook definitions:
1. `canonical_foundation`: Working paper or primary theoretical survey (NBER, arXiv, CEPR, Stanford Encyclopedia, Federal Reserve/BIS working paper) formalizing the governing mathematical model or axiomatic core.
2. `empirical_collision_case`: A real-world policy shock, natural experiment, corporate transaction, or regulatory collision where the canonical model's frictionless assumptions were stress-tested with concrete numbers and dates.
3. `historical_failure_postmortem`: A documented institutional, market, or policy failure (e.g., LTCM, 2008 repo run, ERM crisis, Enron/SVB duration mismatch, sovereign default, auction collusion failure) caused by violating a core hypothesis or boundary condition of this unit.
4. `dissenting_base_rate_audit`: Peer-reviewed empirical critique, replication failure, omitted-denominator dataset, or rival school rebuttal (e.g., behavioral/institutionalist vs. neoclassical, post-Keynesian vs. New Keynesian, Knightian uncertainty vs. Bayesian prior) with explicit base rates.

### Output Schema (Strict JSON Only)
Return a single valid JSON object obeying every field constraint:
{{
  "epistemology_class": "empirical_policy | theoretical_formal | historical_institutional | market_microstructure | philosophical_normative",
  "query_angles": {{
    "canonical_foundation": "targeted query for NBER/arXiv/BIS/SEP primary formal paper on {topic}",
    "empirical_collision_case": "targeted query for real-world empirical collision case or natural experiment with quantitative metrics",
    "historical_failure_postmortem": "targeted query for historical crisis, market breakdown, or policy post-mortem violating model assumptions",
    "dissenting_base_rate_audit": "targeted query for empirical rebuttal, longitudinal base rates, and omitted denominators"
  }},
  "collision_hypotheses": [
    "Hypothesis 1: exact canonical assumption most vulnerable to real-world liquidity, incentive, or information friction",
    "Hypothesis 2: exact omitted denominator or survivorship bias that distorts naive empirical evaluations of {topic}"
  ],
  "domains": [
    "1 to 3 canonical academic domains from: Microeconomics, Macroeconomics, Game Theory, Epistemology, Corporate Finance, Quantitative Methods, Political Economy"
  ]
}}

### Completion Criteria
- `epistemology_class` matches one of the 5 enum values verbatim.
- All 4 `query_angles` keys are non-empty, domain-specific strings optimized for Tier-1/Tier-2 primary retrieval.
- Output consists solely of the raw JSON object with no Markdown fences or commentary."""

_VALID_EPISTEMOLOGY_CLASSES: frozenset[str] = frozenset({
    "empirical_policy",
    "theoretical_formal",
    "historical_institutional",
    "market_microstructure",
    "philosophical_normative",
})

RECON_EPISTEMOLOGY_PROMPT = """You are a tier-1 primary research strategist classifying a topic's epistemic structure and designing discriminating reconnaissance queries.

TOPIC
{topic}

EPISTEMOLOGY CLASSIFICATION
Select the single best-fitting `epistemology_class` from these five exact categories:
- `empirical_policy`: public policy, regulation, fiscal/monetary interventions, macroeconomics, healthcare, energy, or climate outcomes adjudicated by data and natural experiments.
- `theoretical_formal`: mathematics, computer science, formal logic, game theory, physics, or axiomatic models adjudicated by proof and formal derivation.
- `historical_institutional`: statecraft, constitutional law, diplomacy, institutional evolution, or historical turning points adjudicated by archival records and primary texts.
- `market_microstructure`: financial markets, mechanism design, auctions, corporate governance, pricing dynamics, or industrial organization adjudicated by filings, order-book mechanics, and market structure.
- `philosophical_normative`: ethics, political philosophy, jurisprudence, epistemology, or value trade-offs adjudicated by conceptual coherence, competing traditions, and normative argument.

OUTPUT SCHEMA (STRICT JSON ONLY)
Return a single valid JSON object obeying each co-located field rule:
{{
  "epistemology_class": "empirical_policy | theoretical_formal | historical_institutional | market_microstructure | philosophical_normative",
  "query_angles": {{
    "primary_proposal": "targeted open-access search query retrieving the strongest tier-1 primary case, official text, or foundational paper",
    "dissenting_critique": "targeted open-access search query retrieving the sharpest peer-reviewed rebuttal, minority opinion, or structural counter-argument",
    "empirical_base_rates": "targeted open-access search query retrieving longitudinal datasets, base rates, denominators, or natural experiments"
  }},
  "domains": [
    "1 to 3 canonical academic subject domains (e.g., Economics, Law, Political Science, Philosophy, Finance, History, Mathematics)"
  ]
}}

COMPLETION CRITERIA
- `epistemology_class` matches one of the five enum strings verbatim.
- All three `query_angles` keys (`primary_proposal`, `dissenting_critique`, `empirical_base_rates`) contain concise, discriminating search strings tailored to `{topic}`.
- `domains` contains 1 to 3 canonical subject domain names suitable for book-library filtering.
- Output consists solely of the raw JSON object with no surrounding Markdown fences or commentary."""


def _normalized_host(url: str) -> str:
    host = (urlparse(url).hostname or "").strip().lower().rstrip(".")
    return host[4:] if host.startswith("www.") else host


def _host_matches(host: str, domains: frozenset[str]) -> bool:
    if not host:
        return False
    return host in domains or any(host.endswith(f".{d}") for d in domains)


def is_ip_blocked(ip_str: str) -> bool:
    """Block private, loopback, link-local, CGNAT 100.64.0.0/10, multicast, and reserved IPs."""
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
        return True
    if isinstance(ip, ipaddress.IPv4Address) and ip in _CGNAT_NET:
        return True
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        return is_ip_blocked(str(ip.ipv4_mapped))
    return False


def validate_and_resolve_url(url: str) -> tuple[str, list[str]]:
    """Validate http/https scheme and resolve DNS to non-blocked public IPs."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Blocked URL scheme: {parsed.scheme!r}")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError("Missing hostname")
    if host in ("localhost", "localhost.localdomain"):
        raise ValueError(f"Blocked loopback host: {host}")

    # Direct IP literal check
    try:
        ipaddress.ip_address(host)
        if is_ip_blocked(host):
            raise ValueError(f"Blocked IP literal: {host}")
        return host, [host]
    except ValueError as exc:
        if "Blocked IP literal" in str(exc):
            raise

    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ValueError(f"DNS resolution failed for {host}: {exc}") from exc

    ips: list[str] = []
    for info in infos:
        ip_s = str(info[4][0])
        if is_ip_blocked(ip_s):
            raise ValueError(f"Blocked resolved IP {ip_s} for host {host}")
        if ip_s not in ips:
            ips.append(ip_s)
    if not ips:
        raise ValueError(f"No valid public IPs resolved for {host}")
    return host, ips


async def safe_fetch_url(
    url: str,
    *,
    client: httpx.AsyncClient | None = None,
    max_hops: int = 3,
) -> tuple[str, str, bytes]:
    """SSRF-proof & DoS-proof 1-hop fetcher with redirect validation and stream size caps."""
    current_url = url
    owns = client is None
    cli = client or httpx.AsyncClient(follow_redirects=False, timeout=httpx.Timeout(15.0, connect=5.0))
    try:
        for _ in range(max_hops + 1):
            _host, _pinned_ips = await asyncio.to_thread(validate_and_resolve_url, current_url)
            async with cli.stream("GET", current_url, headers={"User-Agent": "NalandaOxfordStudio/2.0"}, follow_redirects=False) as resp:
                if resp.status_code in (301, 302, 303, 307, 308):
                    loc = resp.headers.get("location")
                    if not loc:
                        raise ValueError("Redirect without Location header")
                    current_url = urljoin(current_url, loc)
                    continue

                resp.raise_for_status()
                ctype = (resp.headers.get("content-type") or "").lower()
                is_pdf = "application/pdf" in ctype or current_url.lower().endswith(".pdf")
                cap = _MAX_PDF_BYTES if is_pdf else _MAX_HTML_BYTES

                buf = bytearray()
                async for chunk in resp.aiter_bytes(chunk_size=65536):
                    buf.extend(chunk)
                    if len(buf) > cap:
                        raise ValueError(f"Response exceeded {cap} byte cap")
                return current_url, ctype, bytes(buf)

        raise ValueError(f"Exceeded max redirect hops ({max_hops})")
    finally:
        if owns:
            await cli.aclose()


def extract_pdf_in_subprocess(pdf_bytes: bytes, max_pages: int = 50, timeout_sec: int = 15) -> str:
    """Extract text from <=50 PDF pages in an isolated subprocess with 15s timeout."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(pdf_bytes)
        tmp_path = Path(tmp.name)

    script = (
        "import sys, pymupdf; "
        "doc = pymupdf.open(sys.argv[1]); "
        "limit = min(len(doc), int(sys.argv[2])); "
        "parts = [doc[i].get_text('text') for i in range(limit)]; "
        "sys.stdout.write('\\n\\n'.join(parts))"
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", script, str(tmp_path), str(max_pages)],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=True,
        )
        return proc.stdout
    finally:
        tmp_path.unlink(missing_ok=True)


def detect_paywall_stub(url: str, title: str, text: str) -> bool:
    """Detect paywall walls, login gates, and truncated teaser stubs."""
    host = _normalized_host(url)
    wc = len((text or "").split())
    low = f"{title or ''} {(text or '')[:3000]}".lower()
    marker_hits = sum(1 for m in _PAYWALL_MARKERS if m in low)

    if marker_hits >= 2:
        return True
    if marker_hits >= 1 and wc < 250:
        return True
    if _host_matches(host, _KNOWN_PAYWALL_DOMAINS) and wc < 220:
        return True
    return False


def classify_source_tier(url: str, title: str, text: str) -> tuple[SourceTier, int, bool]:
    """Return (source_tier, credibility_score [0..100], is_paywalled).

    Tier hierarchy:
    - tier1_primary: Central banks, multilaterals, courts, .gov/.edu/.europa.eu, Tier-1 think tanks/OA refs
    - tier2_working_paper: NBER, arXiv, SSRN, RePEc, Crossref/DOI, generic .org
    - tier3_secondary_or_paywalled: Wikipedia/explainers, blogs, or paywalled stubs
    """
    host = _normalized_host(url)
    raw_host = (urlparse(url).hostname or "").strip().lower()
    wc = len((text or "").split())
    is_paywalled = detect_paywall_stub(url, title, text)
    if wc == 0:
        return "tier3_secondary_or_paywalled", 0, is_paywalled
    low = f"{title or ''} {(text or '')[:2000]}".lower()

    score = 50
    raw_tier: SourceTier

    if _host_matches(host, _TIER1_PRIMARY_DOMAINS) or any(
        raw_host.endswith(tld) for tld in _TIER1_PRIMARY_TLDS
    ):
        raw_tier = "tier1_primary"
        score += 32
    elif _host_matches(host, _TIER2_WORKING_PAPER_DOMAINS):
        raw_tier = "tier2_working_paper"
        score += 22
    elif _host_matches(host, _SECONDARY_EXPLAINER_DOMAINS):
        raw_tier = "tier3_secondary_or_paywalled"
        score += 2
    elif raw_host.endswith(".org"):
        raw_tier = "tier2_working_paper"
        score += 12
    else:
        raw_tier = "tier3_secondary_or_paywalled"

    if wc >= 500:
        score += 15
    elif wc >= 300:
        score += 12
    elif wc >= 120:
        score += 6
    elif wc < 60:
        score -= 25

    slop_hits = sum(1 for m in _SEO_SLOP_MARKERS if m in low)
    score -= slop_hits * 15

    if is_paywalled:
        source_tier: SourceTier = "tier3_secondary_or_paywalled"
        score -= 45
    else:
        source_tier = raw_tier

    return source_tier, max(0, min(100, score)), is_paywalled


def score_credibility(url: str, title: str, text: str) -> int:
    """Domain-agnostic 0-100 anti-SEO-slop credibility scoring (cutoff >= 55)."""
    return classify_source_tier(url, title, text)[1]


def _sanitize_attr(val: str, max_len: int = 180) -> str:
    cleaned = re.sub(r'["<>\\\r\n]+', " ", val or "").strip()
    return re.sub(r"\s+", " ", cleaned)[:max_len]


def wrap_untrusted_research(
    text: str,
    source_url: str,
    *,
    title: str = "",
    publisher: str = "",
    source_tier: str = "",
    angle: str = "",
) -> str:
    """Nonce-delimited wrapping isolating untrusted web text from instructions."""
    nonce = secrets.token_hex(6)
    attrs = [f'url="{_sanitize_attr(source_url, 500)}"']
    if title:
        attrs.append(f'title="{_sanitize_attr(title, 180)}"')
    if publisher:
        attrs.append(f'publisher="{_sanitize_attr(publisher, 120)}"')
    if source_tier:
        attrs.append(f'tier="{_sanitize_attr(source_tier, 40)}"')
    if angle:
        attrs.append(f'angle="{_sanitize_attr(angle, 40)}"')
    attr_str = " ".join(attrs)
    return f"<UNTRUSTED_WEB_SOURCE_{nonce} {attr_str}>\n{text}\n</UNTRUSTED_WEB_SOURCE_{nonce}>"


async def recon_epistemology(
    router: ModelRouter,
    topic: str,
    *,
    domain: str = "Oxford PPE & Quantitative Economics",
    canonical_anchor: str = "Canonical formal axioms and equilibrium invariants",
) -> dict[str, Any]:
    """Phase-0 Epistemology Recon using LIGHTNING 30B (5-class taxonomy + 4 orthogonal Delta-RAG collision angles)."""
    fallback_angles = {
        "canonical_foundation": f"{topic} working paper formal model NBER arXiv",
        "empirical_collision_case": f"{topic} empirical collision natural experiment policy shock",
        "historical_failure_postmortem": f"{topic} historical crisis post-mortem failure modes",
        "dissenting_base_rate_audit": f"{topic} empirical critique base rates omitted denominator",
        "primary_proposal": f"{topic} policy framework institutional report",
        "dissenting_critique": f"{topic} critique counterargument failure modes",
        "empirical_base_rates": f"{topic} empirical data base rates natural experiment",
    }
    prompt = UPGRADED_RECON_EPISTEMOLOGY_PROMPT.format(
        topic=topic,
        domain=domain,
        canonical_anchor=canonical_anchor,
    )
    try:
        resp = await router.dispatch_chat(
            task_type="epistemology_recon",
            messages=[{"role": "user", "content": prompt}],
            priority=1,
            temperature=0.1,
            max_tokens=550,
            use_cache=True,
            ttl_seconds=3600,
        )
        parsed = parse_llm_json(resp["choices"][0]["message"]["content"])
        if not isinstance(parsed, dict):
            raise ValueError("Non-dict recon response")
    except Exception:
        return {
            "epistemology_class": "empirical_policy",
            "query_angles": fallback_angles,
            "queries": [fallback_angles[k] for k in _UPGRADED_COLLISION_ANGLES],
            "collision_hypotheses": [
                f"Frictionless equilibrium assumptions in {topic} break under endogenous liquidity or information constraints.",
                f"Naive empirical evaluations of {topic} omit survivorship and denominator base-rate adjustments.",
            ],
            "domains": ["Economics"],
        }

    ep_cls = str(parsed.get("epistemology_class") or "empirical_policy").strip()
    if ep_cls not in _VALID_EPISTEMOLOGY_CLASSES:
        ep_cls = "empirical_policy"

    raw_angles = parsed.get("query_angles") if isinstance(parsed.get("query_angles"), dict) else {}
    raw_q_val = parsed.get("queries")
    q_list = raw_q_val if isinstance(raw_q_val, list) else ([raw_q_val] if isinstance(raw_q_val, str) else [])
    raw_queries = [str(q).strip() for q in q_list if str(q).strip()]

    # Support both upgraded 4-angle collision schema and legacy 3-angle schema seamlessly
    alias_map = {
        "canonical_foundation": "primary_proposal",
        "empirical_collision_case": "empirical_base_rates",
        "historical_failure_postmortem": "dissenting_critique",
        "dissenting_base_rate_audit": "dissenting_critique",
        "primary_proposal": "canonical_foundation",
        "dissenting_critique": "historical_failure_postmortem",
        "empirical_base_rates": "empirical_collision_case",
    }
    query_angles: dict[str, str] = {}
    for idx, key in enumerate(_UPGRADED_COLLISION_ANGLES):
        val = str(raw_angles.get(key) or raw_angles.get(alias_map[key]) or "").strip()
        if not val and idx < len(raw_queries):
            val = raw_queries[idx]
        query_angles[key] = val or fallback_angles[key]

    for idx, key in enumerate(_CANONICAL_QUERY_ANGLES):
        val = str(raw_angles.get(key) or raw_angles.get(alias_map[key]) or "").strip()
        if not val and idx < len(raw_queries):
            val = raw_queries[idx]
        query_angles[key] = val or fallback_angles[key]

    queries = [query_angles[k] for k in _UPGRADED_COLLISION_ANGLES]
    raw_hyps = parsed.get("collision_hypotheses")
    hyps = (
        [str(h).strip() for h in raw_hyps if str(h).strip()]
        if isinstance(raw_hyps, list)
        else []
    )
    raw_d_val = parsed.get("domains")
    d_list = raw_d_val if isinstance(raw_d_val, list) else ([raw_d_val] if isinstance(raw_d_val, str) else [])
    raw_domains = [re.sub(r"[^a-zA-Z0-9_\-:./ &(),]+", "", str(d)).strip() for d in d_list]
    domains = [d for d in raw_domains if d] or ["Economics"]
    return {
        "epistemology_class": ep_cls,
        "query_angles": query_angles,
        "queries": queries,
        "collision_hypotheses": hyps,
        "domains": domains,
    }


_EXHAUSTED_TAVILY_KEYS: dict[str, float] = {}
_TAVILY_QUOTA_STATUS_CODES = {401, 403, 429, 432, 500, 502, 503, 504}
_TAVILY_BLACKLIST_TTL_SEC = 900.0


_TAVILY_LOCKS: weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, asyncio.Lock] = weakref.WeakKeyDictionary()


def _get_tavily_lock() -> asyncio.Lock:
    loop = asyncio.get_running_loop()
    lock = _TAVILY_LOCKS.get(loop)
    if lock is None:
        lock = asyncio.Lock()
        _TAVILY_LOCKS[loop] = lock
    return lock


def reset_tavily_exhaustion() -> None:
    """Clear the in-memory set of exhausted Tavily API keys."""
    _EXHAUSTED_TAVILY_KEYS.clear()


async def _search_tavily_sequential(
    cli: httpx.AsyncClient, topic: str
) -> list[dict[str, str]]:
    """Query Tavily with strict sequential failover (Key 1 -> Key 2 -> Key 3) and live telemetry."""
    async with _get_tavily_lock():
        results: list[dict[str, str]] = []
        now = time.monotonic()
        ordered_keys = settings.ordered_tavily_keys()
        for attempt_idx, key in enumerate(ordered_keys):
            slot_name = f"TAVILY_KEY_{min(3, attempt_idx + 1)}"
            exp = _EXHAUSTED_TAVILY_KEYS.get(key)
            if exp is not None and now < exp:
                continue
            t_call = time.monotonic()
            req_payload = {"query": topic, "max_results": 5}
            try:
                r = await cli.post(
                    "https://api.tavily.com/search",
                    json={"api_key": key, "query": topic, "max_results": 5},
                )
            except Exception as exc:
                telemetry.record_api_call(
                    provider="tavily",
                    model_id="tavily/search",
                    endpoint="https://api.tavily.com/search",
                    task_type="live_research_search",
                    key_slot=slot_name,
                    status_code=0,
                    ok=False,
                    latency_ms=(time.monotonic() - t_call) * 1000.0,
                    request_payload=req_payload,
                    failover_attempt=attempt_idx,
                    error_message=f"{type(exc).__name__}: {exc}",
                )
                _EXHAUSTED_TAVILY_KEYS[key] = now + _TAVILY_BLACKLIST_TTL_SEC
                continue
            latency_ms = (time.monotonic() - t_call) * 1000.0
            if r.status_code == 200:
                resp_json = r.json()
                telemetry.record_api_call(
                    provider="tavily",
                    model_id="tavily/search",
                    endpoint="https://api.tavily.com/search",
                    task_type="live_research_search",
                    key_slot=slot_name,
                    status_code=200,
                    ok=True,
                    latency_ms=latency_ms,
                    request_payload=req_payload,
                    response_payload=resp_json,
                    failover_attempt=attempt_idx,
                )
                for item in resp_json.get("results", []):
                    results.append(
                        {"url": item.get("url", ""), "title": item.get("title", ""), "angle": "tavily"}
                    )
                break
            telemetry.record_api_call(
                provider="tavily",
                model_id="tavily/search",
                endpoint="https://api.tavily.com/search",
                task_type="live_research_search",
                key_slot=slot_name,
                status_code=r.status_code,
                ok=False,
                latency_ms=latency_ms,
                request_payload=req_payload,
                response_payload=r.text[:300],
                failover_attempt=attempt_idx,
                error_message=f"HTTP {r.status_code}",
            )
            if r.status_code in _TAVILY_QUOTA_STATUS_CODES:
                _EXHAUSTED_TAVILY_KEYS[key] = now + _TAVILY_BLACKLIST_TTL_SEC
                continue
            break
        return results


async def _search_google_news_rss(cli: httpx.AsyncClient, q_enc: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        r = await cli.get(f"https://news.google.com/rss/search?q={q_enc}&hl=en-US&gl=US&ceid=US:en")
        if r.status_code == 200:
            root = ET.fromstring(r.text)
            for item in root.findall(".//item")[:4]:
                link = (item.findtext("link") or "").strip()
                title = (item.findtext("title") or "").strip()
                if link:
                    out.append({"url": link, "title": title, "angle": "news_rss"})
    except Exception:
        pass
    return out


async def _search_crossref(cli: httpx.AsyncClient, q_enc: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        r = await cli.get(f"https://api.crossref.org/works?query={q_enc}&rows=3")
        if r.status_code == 200:
            for item in r.json().get("message", {}).get("items", []):
                u = (item.get("URL") or "").strip()
                t = ((item.get("title") or [""])[0] or "").strip()
                if u:
                    out.append({"url": u, "title": t, "angle": "crossref"})
    except Exception:
        pass
    return out


async def _search_arxiv(cli: httpx.AsyncClient, q_enc: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        r = await cli.get(f"https://export.arxiv.org/api/query?search_query=all:{q_enc}&max_results=3")
        if r.status_code == 200:
            root = ET.fromstring(r.text)
            ns = {"a": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("a:entry", ns):
                u = (entry.findtext("a:id", default="", namespaces=ns) or "").strip()
                t = (entry.findtext("a:title", default="", namespaces=ns) or "").strip()
                if u:
                    out.append({"url": u, "title": t, "angle": "arxiv"})
    except Exception:
        pass
    return out


async def _search_wikipedia(cli: httpx.AsyncClient, q_enc: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        r = await cli.get(
            f"https://en.wikipedia.org/w/api.php?action=opensearch&search={q_enc}&limit=2&format=json"
        )
        if r.status_code == 200:
            arr = r.json()
            if isinstance(arr, list) and len(arr) >= 4:
                for t, u in zip(arr[1], arr[3]):
                    if u:
                        out.append({"url": str(u).strip(), "title": str(t).strip(), "angle": "wikipedia"})
    except Exception:
        pass
    return out


async def search_open_feeds(
    topic: str,
    *,
    client: httpx.AsyncClient | None = None,
    query_angle: str = "",
) -> list[dict[str, str]]:
    """Query Tavily (strict sequential failover) concurrently with zero-key feeds (Google News RSS, Crossref, arXiv, Wikipedia)."""
    owns = client is None
    cli = client or httpx.AsyncClient(timeout=httpx.Timeout(12.0, connect=5.0))
    q_enc = quote_plus(topic)

    try:
        feed_batches = await asyncio.gather(
            _search_tavily_sequential(cli, topic),
            _search_google_news_rss(cli, q_enc),
            _search_crossref(cli, q_enc),
            _search_arxiv(cli, q_enc),
            _search_wikipedia(cli, q_enc),
            return_exceptions=True,
        )
    finally:
        if owns:
            await cli.aclose()

    seen: set[str] = set()
    unique: list[dict[str, str]] = []
    for batch in feed_batches:
        if not isinstance(batch, list):
            continue
        for c in batch:
            u = c.get("url", "").strip()
            if u and u not in seen:
                seen.add(u)
                entry = dict(c)
                if query_angle:
                    entry["query_angle"] = query_angle
                unique.append(entry)
    return unique


def _chunk_document_text(
    text: str,
    *,
    split_threshold: int = 6000,
    max_chunk_chars: int = 5500,
    max_chunks: int = 3,
) -> list[str]:
    """Split long primary texts (>6k chars) into up to 3 paragraph-aligned chunks."""
    cleaned = (text or "").strip()
    if not cleaned:
        return []
    if len(cleaned) <= split_threshold:
        return [cleaned]

    segments: list[str] = []
    for raw_para in re.split(r"\n\s*\n", cleaned):
        para = raw_para.strip()
        while len(para) > max_chunk_chars:
            cut = para.rfind(" ", 0, max_chunk_chars)
            piece = para[: cut if cut > max_chunk_chars // 2 else max_chunk_chars].strip()
            if not piece:
                piece = para[:max_chunk_chars]
            segments.append(piece)
            para = para[len(piece) :].strip()
        if para:
            segments.append(para)

    chunks: list[str] = []
    buf: list[str] = []
    buf_len = 0

    for seg in segments:
        add_len = len(seg) + (2 if buf else 0)
        if buf and buf_len + add_len > max_chunk_chars:
            chunks.append("\n\n".join(buf))
            if len(chunks) >= max_chunks:
                return chunks
            buf = [seg]
            buf_len = len(seg)
        else:
            buf.append(seg)
            buf_len += add_len

    if buf and len(chunks) < max_chunks:
        chunks.append("\n\n".join(buf))
    return chunks[:max_chunks]


def _prioritize_candidates(
    candidates: list[dict[str, str]],
    *,
    limit: int = 12,
    max_per_host: int = 2,
) -> list[dict[str, str]]:
    """Order candidate URLs by static host tier (Tier 1 > Tier 2 > unknown > secondary/paywall)."""
    def _static_rank(item: dict[str, str]) -> int:
        u = item.get("url", "")
        host = _normalized_host(u)
        raw_host = (urlparse(u).hostname or "").strip().lower().rstrip(".")
        if _host_matches(host, _KNOWN_PAYWALL_DOMAINS):
            return 4
        if _host_matches(host, _TIER1_PRIMARY_DOMAINS) or any(raw_host.endswith(t) for t in _TIER1_PRIMARY_TLDS):
            return 0
        if _host_matches(host, _TIER2_WORKING_PAPER_DOMAINS):
            return 1
        if _host_matches(host, _SECONDARY_EXPLAINER_DOMAINS):
            return 3
        if raw_host.endswith(".org"):
            return 1
        return 2

    ranked = sorted(candidates, key=_static_rank)
    selected: list[dict[str, str]] = []
    host_counts: dict[str, int] = {}
    for item in ranked:
        host = _normalized_host(item.get("url", "")) or "unknown"
        if host_counts.get(host, 0) >= max_per_host:
            continue
        host_counts[host] = host_counts.get(host, 0) + 1
        selected.append(item)
        if len(selected) >= limit:
            break
    return selected


async def _fetch_and_evaluate(
    item: dict[str, str],
    *,
    sem: asyncio.Semaphore,
    cli: httpx.AsyncClient,
) -> dict[str, Any]:
    """Bounded-concurrency SSRF-proof fetch + text extraction + tier/paywall classification."""
    async with sem:
        try:
            final_url, ctype, raw_bytes = await safe_fetch_url(item["url"], client=cli)
            if "application/pdf" in ctype or final_url.lower().endswith(".pdf"):
                text = await asyncio.to_thread(extract_pdf_in_subprocess, raw_bytes)
            else:
                html_str = raw_bytes.decode("utf-8", errors="ignore")
                text = (await asyncio.to_thread(trafilatura.extract, html_str)) or ""
            title = (item.get("title") or "").strip() or (urlparse(final_url).hostname or "Source")
            tier, score, is_paywalled = classify_source_tier(final_url, title, text)
            return {
                "ok": True,
                "final_url": final_url,
                "title": title,
                "text": text,
                "source_tier": tier,
                "score": score,
                "is_paywalled": is_paywalled,
                "angle": item.get("angle", "open_web"),
                "query_angle": item.get("query_angle", ""),
            }
        except Exception:
            return {"ok": False, "is_paywalled": False}


async def run_live_research(
    *,
    router: ModelRouter,
    rag: BookRAGStore,
    topic: str,
    topic_slug: str,
    domains: list[str] | None = None,
    ttl_hours: int = 168,
) -> dict[str, Any]:
    """Phase-0 recon -> concurrent open-feed search -> bounded SSRF-proof fetch -> tier/paywall filter -> sufficiency retry -> multi-chunk upsert."""
    recon = await recon_epistemology(router, topic)
    query_angles = recon.get("query_angles") if isinstance(recon.get("query_angles"), dict) else {}
    queries = [str(q).strip() for q in (recon.get("queries") or []) if str(q).strip()][:4]
    if not queries:
        queries = [topic]

    angle_pairs: list[tuple[str, str]] = []
    if query_angles:
        for k in _UPGRADED_COLLISION_ANGLES:
            qv = str(query_angles.get(k) or "").strip()
            if qv:
                angle_pairs.append((k, qv))
        if not angle_pairs:
            for k in _CANONICAL_QUERY_ANGLES:
                qv = str(query_angles.get(k) or "").strip()
                if qv:
                    angle_pairs.append((k, qv))
    if not angle_pairs:
        angle_pairs = [(f"angle_{i}", q) for i, q in enumerate(queries, start=1)]

    expires_at = (datetime.now(timezone.utc) + timedelta(hours=ttl_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    pub_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    resolved_domains = domains or recon.get("domains") or ["general"]

    seen_feed_urls: set[str] = set()
    accepted_sources: list[dict[str, Any]] = []
    accepted_final_urls: set[str] = set()
    paywalled_count = 0

    sem = asyncio.Semaphore(5)

    async def _collect_pass(pairs: list[tuple[str, str]], fetch_limit: int) -> None:
        nonlocal paywalled_count
        feed_lists = await asyncio.gather(
            *(search_open_feeds(q, query_angle=ang) for ang, q in pairs),
            return_exceptions=True,
        )
        new_candidates: list[dict[str, str]] = []
        for fl in feed_lists:
            if isinstance(fl, list):
                for item in fl:
                    u = item.get("url", "").strip()
                    if u and u not in seen_feed_urls:
                        seen_feed_urls.add(u)
                        new_candidates.append(item)

        prioritized = _prioritize_candidates(new_candidates, limit=fetch_limit)
        if not prioritized:
            return

        async with httpx.AsyncClient(
            follow_redirects=False, timeout=httpx.Timeout(15.0, connect=5.0)
        ) as fetch_cli:
            evals = await asyncio.gather(
                *(_fetch_and_evaluate(item, sem=sem, cli=fetch_cli) for item in prioritized),
                return_exceptions=True,
            )

        for ev in evals:
            if not isinstance(ev, dict) or not ev.get("ok"):
                continue
            if not str(ev.get("text") or "").strip():
                continue
            if ev.get("is_paywalled"):
                paywalled_count += 1
                continue
            if int(ev.get("score", 0)) < 55:
                continue
            furl = str(ev["final_url"])
            if furl in accepted_final_urls:
                continue
            accepted_final_urls.add(furl)
            accepted_sources.append(ev)

    # Pass 1: Primary opposing-angle search & bounded-concurrency fetch
    await _collect_pass(angle_pairs, fetch_limit=12)

    # Pre-Seal Sufficiency Gate (Blueprint 06): widen once if < 2 non-paywalled sources passed
    covered_angles = {str(s.get("query_angle") or "") for s in accepted_sources if s.get("query_angle")}
    if len(accepted_sources) < 2 or (len(accepted_sources) < 3 and len(covered_angles) < 2):
        widened_pairs = [
            ("primary_proposal", f"{topic} working paper report pdf open access"),
            ("dissenting_critique", f"{topic} empirical critique counterevidence debate"),
        ]
        await _collect_pass(widened_pairs, fetch_limit=8)

    # Build strict 15-column LanceDB rows (multi-chunking long primary texts up to 3 chunks)
    accepted_docs: list[dict[str, Any]] = []
    sources_summary: list[dict[str, Any]] = []
    tier1_count = 0

    for src in accepted_sources:
        final_url = str(src["final_url"])
        title = str(src["title"])
        text = str(src["text"])
        tier = str(src["source_tier"])
        score = int(src["score"])
        angle = str(src.get("angle") or "open_web")
        q_angle = str(src.get("query_angle") or "")
        publisher = urlparse(final_url).hostname or "unknown"
        if tier == "tier1_primary":
            tier1_count += 1

        doc_id = hashlib.sha256(final_url.encode("utf-8")).hexdigest()[:16]
        chunks = _chunk_document_text(text)
        for idx, chunk_text in enumerate(chunks):
            chunk_id = hashlib.sha256(f"{topic_slug}|{final_url}|{idx}".encode("utf-8")).hexdigest()[:24]
            wrapped = wrap_untrusted_research(
                chunk_text,
                final_url,
                title=title,
                publisher=publisher,
                source_tier=tier,
                angle=q_angle or angle,
            )
            accepted_docs.append(
                {
                    "chunk_id": chunk_id,
                    "parent_id": f"{topic_slug}:{doc_id}",
                    "doc_id": doc_id,
                    "source_type": "live_news" if angle == "news_rss" else "live_research",
                    "topic_slug": topic_slug,
                    "published_date": pub_date,
                    "source_url": final_url,
                    "publisher": publisher,
                    "angle": q_angle or angle,
                    "credibility_score": score,
                    "expires_at": expires_at,
                    "domains": resolved_domains,
                    "text_bm25": f"[{title}] {chunk_text[:4000]}",
                    "markdown_text": wrapped,
                }
            )

        sources_summary.append(
            {
                "title": title,
                "url": final_url,
                "publisher": publisher,
                "source_tier": tier,
                "credibility_score": score,
                "angle": q_angle or angle,
                "chunks": len(chunks),
            }
        )

    if accepted_docs:
        vecs = await router.embed_batch([d["text_bm25"] for d in accepted_docs], input_type="passage", priority=1)
        valid_docs: list[dict[str, Any]] = []
        for doc, vec in zip(accepted_docs, vecs):
            doc["vector"] = [float(x) for x in vec]
            valid_docs.append(doc)
        if valid_docs:
            rag.upsert_live_research(valid_docs)
        accepted_docs = valid_docs

    final_angles_covered = sorted({str(s.get("query_angle") or "") for s in accepted_sources if s.get("query_angle")})
    return {
        "epistemology_class": recon.get("epistemology_class", "empirical_policy"),
        "queries": recon.get("queries", [topic]),
        "domains": resolved_domains,
        "upserted_chunks": len(accepted_docs),
        "sources_summary": sources_summary,
        "paywalled_count": paywalled_count,
        "tier1_count": tier1_count,
        "opposing_angles_covered": final_angles_covered,
    }
