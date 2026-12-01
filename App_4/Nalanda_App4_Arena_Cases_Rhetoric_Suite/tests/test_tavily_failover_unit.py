"""Unit tests for Tavily key loading, secret redaction, and strict sequential failover."""

from __future__ import annotations

import asyncio
from unittest.mock import patch

import httpx

from backend import live_researcher
from backend.config import StudioSettings, redact_secrets


def _fake_open_feed_response(url: str) -> httpx.Response:
    if "news.google.com" in url:
        return httpx.Response(
            200,
            text="<rss><channel><item><title>News</title><link>https://example.org/news</link></item></channel></rss>",
        )
    if "api.crossref.org" in url:
        return httpx.Response(200, json={"message": {"items": []}})
    if "export.arxiv.org" in url:
        return httpx.Response(200, text="<feed xmlns='http://www.w3.org/2005/Atom'></feed>")
    if "en.wikipedia.org" in url:
        return httpx.Response(
            200,
            json=["topic", ["Topic"], ["desc"], ["https://en.wikipedia.org/wiki/Topic"]],
        )
    return httpx.Response(404)


def test_ordered_tavily_keys_and_fallback():
    s1 = StudioSettings(_env_file=None, TAVILY_API_KEYS="k1, k2 , k3", TAVILY_API_KEY="fallback")
    assert s1.ordered_tavily_keys() == ["k1", "k2", "k3"]

    s2 = StudioSettings(_env_file=None, TAVILY_API_KEYS="", TAVILY_API_KEY="fallback-only")
    assert s2.ordered_tavily_keys() == ["fallback-only"]

    s3 = StudioSettings(_env_file=None, TAVILY_API_KEYS="", TAVILY_API_KEY="")
    assert s3.ordered_tavily_keys() == []


def test_redact_secrets_masks_tvly_keys():
    msg = "Tavily error for key tvly-test-abc_123XYZ and tvly-another99"
    redacted = redact_secrets(msg)
    assert "tvly-" not in redacted
    assert redacted.count("[REDACTED]") == 2


def test_tavily_sequential_failover_and_clean_stop():
    live_researcher.reset_tavily_exhaustion()
    try:
        tavily_calls: list[str] = []
        status_by_key = {
            "tvly-key-1": 432,
            "tvly-key-2": 429,
            "tvly-key-3": 200,
        }

        async def handler(request: httpx.Request) -> httpx.Response:
            url = str(request.url)
            if url == "https://api.tavily.com/search":
                import json

                payload = json.loads(request.content.decode("utf-8"))
                key = payload["api_key"]
                tavily_calls.append(key)
                code = status_by_key[key]
                if code == 200:
                    return httpx.Response(
                        200,
                        json={"results": [{"url": "https://example.edu/paper", "title": "Paper"}]},
                    )
                return httpx.Response(code, json={"detail": "quota exceeded"})
            return _fake_open_feed_response(url)

        async def run_scenario():
            transport = httpx.MockTransport(handler)
            test_settings = StudioSettings(
                _env_file=None,
                TAVILY_API_KEYS="tvly-key-1,tvly-key-2,tvly-key-3",
            )
            async with httpx.AsyncClient(transport=transport) as cli:
                with patch.object(live_researcher, "settings", test_settings):
                    # 1) Key 1 (432) -> Key 2 (429) -> Key 3 (200)
                    res1 = await live_researcher.search_open_feeds("monetary policy", client=cli)
                    assert tavily_calls == ["tvly-key-1", "tvly-key-2", "tvly-key-3"]
                    assert any(r["angle"] == "tavily" for r in res1)
                    assert any(r["angle"] == "wikipedia" for r in res1)

                    # 2) Subsequent call skips exhausted Key 1 & Key 2, goes straight to Key 3
                    tavily_calls.clear()
                    status_by_key["tvly-key-3"] = 432
                    res2 = await live_researcher.search_open_feeds("monetary policy", client=cli)
                    assert tavily_calls == ["tvly-key-3"]
                    assert not any(r["angle"] == "tavily" for r in res2)
                    assert any(r["angle"] == "wikipedia" for r in res2)
                    assert any(r["angle"] == "news_rss" for r in res2)

                    # 3) All keys exhausted -> clean stop (no further Tavily calls, open feeds still work)
                    tavily_calls.clear()
                    res3 = await live_researcher.search_open_feeds("monetary policy", client=cli)
                    assert tavily_calls == []
                    assert any(r["angle"] == "wikipedia" for r in res3)

        asyncio.run(run_scenario())
    finally:
        live_researcher.reset_tavily_exhaustion()
