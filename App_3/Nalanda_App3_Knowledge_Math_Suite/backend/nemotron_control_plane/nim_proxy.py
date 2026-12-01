"""HTTP transport, exact NVIDIA NIM endpoint adapters, 4-key sequential failover, cloud fallbacks, telemetry instrumentation, and hardened JSON parser."""

from __future__ import annotations

import base64
import io
import json
import re
import time
from typing import Any, Callable, Literal

import httpx
import numpy as np
from PIL import Image

from backend.config import settings
from backend.telemetry_engine import telemetry


_THINK_CLOSED_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_THINK_UNCLOSED_RE = re.compile(r"<think>.*$", re.DOTALL | re.IGNORECASE)
_FENCED_BLOCK_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE)
_LATEX_ESCAPABLE_RE = re.compile(
    r'(?<!\\)\\(?=(?:frac|forall|tfrac|dfrac|theta|tau|times|to|text|textbf|textit|texttt|tilde|tan|beta|binom|bar|begin|bf|big|Big|bullet|nu|neq|ne|nabla|ni|not|newline|noindent|rho|right|rightarrow|re|rangle|rceil|rfloor|rbrace|mathbb|mathcal|mathrm|sqrt|sum|sin|cos|log|ln|lim|int|infty|left|alpha|gamma|delta|epsilon|lambda|mu|pi|sigma|omega|cdot|leq|geq|approx|equiv|subset|in|cup|cap|partial|underline|uparrow|underset|underbrace)\b)'
)
_NON_JSON_ESCAPE_RE = re.compile(r'(?<!\\)\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})')


def _escape_latex_in_json(raw: str) -> str:
    """Double-escape LaTeX macros (including \\frac, \\theta, \\beta, \\to, \\underline) BEFORE json.loads."""
    step1 = _LATEX_ESCAPABLE_RE.sub(r"\\\\", raw)
    return _NON_JSON_ESCAPE_RE.sub(r"\\\\", step1)


def _escape_control_chars_in_strings(raw: str) -> str:
    """Escape raw unescaped control chars/newlines inside JSON string literals."""
    out: list[str] = []
    in_string = False
    escaped = False
    for ch in raw:
        if in_string:
            if escaped:
                out.append(ch)
                escaped = False
            elif ch == "\\":
                out.append(ch)
                escaped = True
            elif ch == '"':
                out.append(ch)
                in_string = False
            elif ord(ch) < 0x20:
                if ch == "\n":
                    out.append("\\n")
                elif ch == "\r":
                    out.append("\\r")
                elif ch == "\t":
                    out.append("\\t")
                else:
                    out.append(f"\\u{ord(ch):04x}")
            else:
                out.append(ch)
        else:
            if ch == '"':
                in_string = True
            out.append(ch)
    return "".join(out)


def _try_decode_json_candidate(candidate: str) -> tuple[bool, Any]:
    """Attempt raw_decode at each '{' or '[' in candidate, prioritizing LaTeX-safe + control-escaped forms."""
    text = candidate.strip()
    if not text:
        return False, None

    latex_and_ctrl = _escape_control_chars_in_strings(_escape_latex_in_json(text))
    ctrl_only = _escape_control_chars_in_strings(text)

    decoders = (json.JSONDecoder(strict=True), json.JSONDecoder(strict=False))
    variants = (latex_and_ctrl, ctrl_only, text)

    for variant in variants:
        stripped = variant.strip()
        if stripped.startswith("["):
            for dec in decoders:
                try:
                    obj, end = dec.raw_decode(stripped)
                    if end == len(stripped):
                        return True, obj
                except json.JSONDecodeError:
                    continue

        obj_starts = [idx for idx, ch in enumerate(variant) if ch == "{"]
        arr_starts = [idx for idx, ch in enumerate(variant) if ch == "["]
        for s in obj_starts + arr_starts:
            sub = variant[s:]
            for dec in decoders:
                try:
                    obj, _ = dec.raw_decode(sub)
                    return True, obj
                except json.JSONDecodeError:
                    continue
    return False, None


def strip_think_tags(text: str) -> str:
    """Strip both closed <think>...</think> and unclosed trailing <think>... blocks."""
    cleaned = _THINK_CLOSED_RE.sub("", text or "")
    cleaned = _THINK_UNCLOSED_RE.sub("", cleaned)
    return cleaned.strip()


def parse_llm_json(raw_text: str) -> Any:
    """Hardened JSON extractor: reject empty -> strip <think> -> fenced blocks -> LaTeX/control-char safe decode."""
    if not raw_text or not raw_text.strip():
        raise ValueError("Empty LLM response")
    cleaned = strip_think_tags(raw_text)
    if not cleaned:
        raise ValueError("LLM response contained only <think> trace")

    for m in _FENCED_BLOCK_RE.finditer(cleaned):
        ok, obj = _try_decode_json_candidate(m.group(1))
        if ok:
            return obj

    ok, obj = _try_decode_json_candidate(cleaned)
    if ok:
        return obj

    raise ValueError("Failed to parse JSON from LLM output")


_FAILOVER_STATUS_CODES = frozenset({401, 403, 408, 429, 500, 502, 503, 504})


class NIMProxyClient:
    """Multi-key sequential failover transport to verified NVIDIA NIM (up to 4 keys @ 40 RPM each) + OpenRouter/Gemini fallbacks."""

    def __init__(self, client: httpx.AsyncClient | None = None):
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=httpx.Timeout(240.0, connect=15.0))

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    def _nim_headers(self, key_override: str | None = None) -> dict[str, str]:
        key = (key_override or settings.single_nvidia_key()).strip()
        if not key:
            raise RuntimeError("NVIDIA_API_KEY is not configured")
        return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

    async def _post_with_nvidia_failover(
        self,
        url: str,
        *,
        model_id: str,
        task_type: str,
        json_payload: dict[str, Any] | None = None,
        files_payload: dict[str, Any] | None = None,
        raw_bytes_out: int | None = None,
    ) -> dict[str, Any]:
        """Execute POST against NVIDIA NIM with automatic sequential rotation across NVIDIA_KEY_1..NVIDIA_KEY_4."""
        key_slots = telemetry.select_nvidia_key_order()
        if not key_slots:
            fallback_single = settings.single_nvidia_key()
            if not fallback_single:
                raise RuntimeError("NVIDIA_API_KEY is not configured")
            key_slots = [("NVIDIA_KEY_1", fallback_single)]

        last_exc: Exception | None = None
        for attempt_idx, (slot_name, api_key) in enumerate(key_slots):
            t0 = time.monotonic()
            try:
                if files_payload is not None:
                    headers = {"Authorization": f"Bearer {api_key}"}
                    resp = await self._client.post(url, files=files_payload, headers=headers)
                else:
                    headers = self._nim_headers(api_key)
                    resp = await self._client.post(url, json=json_payload, headers=headers)

                latency_ms = (time.monotonic() - t0) * 1000.0
                status_code = resp.status_code

                if status_code >= 400:
                    err_body = ""
                    try:
                        err_body = resp.text[:300]
                    except Exception:
                        pass
                    telemetry.record_api_call(
                        provider="nvidia",
                        model_id=model_id,
                        endpoint=url,
                        task_type=task_type,
                        key_slot=slot_name,
                        status_code=status_code,
                        ok=False,
                        latency_ms=latency_ms,
                        request_payload=json_payload if json_payload is not None else f"<multipart {raw_bytes_out or 0}B>",
                        response_payload=err_body,
                        bytes_out=raw_bytes_out,
                        failover_attempt=attempt_idx,
                        error_message=f"HTTP {status_code}: {err_body}",
                    )
                    if status_code in _FAILOVER_STATUS_CODES and attempt_idx + 1 < len(key_slots):
                        continue
                    resp.raise_for_status()

                data = resp.json()
                telemetry.record_api_call(
                    provider="nvidia",
                    model_id=model_id,
                    endpoint=url,
                    task_type=task_type,
                    key_slot=slot_name,
                    status_code=status_code,
                    ok=True,
                    latency_ms=latency_ms,
                    request_payload=json_payload if json_payload is not None else f"<multipart {raw_bytes_out or 0}B>",
                    response_payload=data,
                    bytes_out=raw_bytes_out,
                    failover_attempt=attempt_idx,
                )
                return data
            except httpx.HTTPStatusError as exc:
                last_exc = exc
                if exc.response.status_code in _FAILOVER_STATUS_CODES and attempt_idx + 1 < len(key_slots):
                    continue
                raise
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                latency_ms = (time.monotonic() - t0) * 1000.0
                last_exc = exc
                telemetry.record_api_call(
                    provider="nvidia",
                    model_id=model_id,
                    endpoint=url,
                    task_type=task_type,
                    key_slot=slot_name,
                    status_code=0,
                    ok=False,
                    latency_ms=latency_ms,
                    request_payload=json_payload if json_payload is not None else f"<multipart {raw_bytes_out or 0}B>",
                    bytes_out=raw_bytes_out,
                    failover_attempt=attempt_idx,
                    error_message=f"{type(exc).__name__}: {exc}",
                )
                if attempt_idx + 1 < len(key_slots):
                    continue
                raise

        if last_exc is not None:
            raise last_exc
        raise RuntimeError("All configured NVIDIA API keys failed.")

    async def chat_completion(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        temperature: float = 0.2,
        max_tokens: int = 2048,
        enable_thinking: bool = False,
        reasoning_effort: str | None = None,
        json_schema: dict[str, Any] | None = None,
        stream: bool = False,
        task_type: str = "chat_completion",
    ) -> dict[str, Any]:
        """Dispatch chat completion with model-specific verified NIM parameters and 4-key failover."""
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }

        if "super-vl" in model:
            payload["reasoning_effort"] = reasoning_effort or "low"
            payload["chat_template_kwargs"] = {"enable_thinking": enable_thinking}
        elif "lightning" in model:
            payload["chat_template_kwargs"] = {"enable_thinking": False, "force_nonempty_content": True}
            if json_schema:
                payload["response_format"] = {
                    "type": "json_schema",
                    "json_schema": {"name": "intake_signal", "strict": True, "schema": json_schema},
                }
        elif "ultra" in model:
            payload["chat_template_kwargs"] = {
                "enable_thinking": enable_thinking,
                "force_nonempty_content": True,
            }
            if reasoning_effort:
                payload["chat_template_kwargs"]["medium_effort"] = reasoning_effort == "medium"
        elif "bolt" in model:
            payload["skip_special_tokens"] = False
            payload["chat_template_kwargs"] = {"enable_thinking": enable_thinking}

        url = f"{settings.nim_openai_base_url.rstrip('/')}/chat/completions"
        return await self._post_with_nvidia_failover(
            url,
            model_id=model,
            task_type=task_type,
            json_payload=payload,
        )

    async def embed_batch(
        self,
        inputs: list[str],
        *,
        model: str = "nvidia/nemotron-3.5-embed-8b",
        input_type: Literal["passage", "query"] = "passage",
        dimensions: int | None = None,
        longest_edge: int = 1120,
    ) -> list[list[float]]:
        dim = dimensions or settings.embed_dimensions
        payload = {
            "model": model,
            "input": inputs,
            "input_type": input_type,
            "encoding_format": "float",
            "dimensions": dim,
            "longest_edge": longest_edge,
        }
        url = f"{settings.nim_openai_base_url.rstrip('/')}/embeddings"
        resp_json = await self._post_with_nvidia_failover(
            url,
            model_id=model,
            task_type=f"embed_{input_type}",
            json_payload=payload,
        )
        data = resp_json["data"]
        vectors: list[list[float]] = []
        for item in sorted(data, key=lambda x: x["index"]):
            vec = np.asarray(item["embedding"][:dim], dtype=np.float32)
            norm = float(np.linalg.norm(vec))
            if norm > 0:
                vec = vec / norm
            vectors.append(vec.astype(np.float16).tolist())
        return vectors

    async def rerank(
        self,
        query: str,
        passages: list[dict[str, Any]],
        *,
        model: str = "nvidia/nemotron-3.5-rerank-8b",
    ) -> list[dict[str, Any]]:
        payload = {
            "model": model,
            "query": {"text": query},
            "passages": passages,
        }
        resp_json = await self._post_with_nvidia_failover(
            settings.nim_rerank_url,
            model_id=model,
            task_type="rerank",
            json_payload=payload,
        )
        return resp_json.get("rankings", [])

    async def parse_document(
        self, file_bytes: bytes, filename: str, mime_type: str = "application/pdf"
    ) -> dict[str, Any]:
        """Multipart /v1/parse adapter for nemotron-3.5-parse with 4-key failover."""
        files = {"file": (filename, file_bytes, mime_type)}
        return await self._post_with_nvidia_failover(
            settings.nim_parse_url,
            model_id="nvidia/nemotron-3.5-parse",
            task_type="parse",
            files_payload=files,
            raw_bytes_out=len(file_bytes),
        )

    async def ocr_image(self, image_bytes: bytes) -> dict[str, Any]:
        """Adapter for https://ai.api.nvidia.com/v1/cv/nvidia/nemotron-ocr-v2 with 4-key failover."""
        jpg = self.to_jpeg_bytes(image_bytes)
        b64 = base64.b64encode(jpg).decode("ascii")
        payload = {"input": [{"type": "image_url", "url": f"data:image/jpeg;base64,{b64}"}]}
        return await self._post_with_nvidia_failover(
            settings.nim_ocr_url,
            model_id="nvidia/nemotron-ocr-v2",
            task_type="ocr",
            json_payload=payload,
        )

    async def cloud_fallback_chat(
        self,
        *,
        messages: list[dict[str, Any]],
        temperature: float = 0.2,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        """Optional OpenRouter or Gemini API fallback when NIM circuit breaker is open."""
        for m in messages:
            raw_c = m.get("content")
            if isinstance(raw_c, list) and any(
                isinstance(p, dict) and p.get("type") in ("image_url", "image") for p in raw_c
            ):
                raise RuntimeError(
                    "Multimodal image inputs cannot be routed to text-only cloud fallback providers"
                )
        if settings.openrouter_api_key.strip():
            t0 = time.monotonic()
            headers = {
                "Authorization": f"Bearer {settings.openrouter_api_key.strip()}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": "nvidia/llama-3.1-nemotron-70b-instruct",
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            r = await self._client.post(
                "https://openrouter.ai/api/v1/chat/completions", json=payload, headers=headers
            )
            r.raise_for_status()
            data = r.json()
            telemetry.record_api_call(
                provider="openrouter",
                model_id="nvidia/llama-3.1-nemotron-70b-instruct",
                endpoint="https://openrouter.ai/api/v1/chat/completions",
                task_type="cloud_fallback",
                key_slot="OPENROUTER_KEY_1",
                status_code=r.status_code,
                ok=True,
                latency_ms=(time.monotonic() - t0) * 1000.0,
                request_payload=payload,
                response_payload=data,
            )
            return data

        if settings.gemini_api_key.strip():
            t0 = time.monotonic()
            key = settings.gemini_api_key.strip()
            sys_parts: list[dict[str, str]] = []
            contents: list[dict[str, Any]] = []
            for m in messages:
                role = m.get("role", "user")
                raw_content = m.get("content", "")
                if isinstance(raw_content, list):
                    text_parts = [
                        str(p.get("text", ""))
                        for p in raw_content
                        if isinstance(p, dict) and p.get("type") == "text"
                    ]
                    text_val = "\n".join(text_parts) if text_parts else ""
                else:
                    text_val = str(raw_content)
                if role == "system":
                    if text_val:
                        sys_parts.append({"text": text_val})
                else:
                    contents.append(
                        {
                            "role": "model" if role == "assistant" else "user",
                            "parts": [{"text": text_val}],
                        }
                    )
            body: dict[str, Any] = {
                "contents": contents,
                "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
            }
            if sys_parts:
                body["systemInstruction"] = {"parts": sys_parts}
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
            r = await self._client.post(
                url,
                headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                json=body,
            )
            r.raise_for_status()
            data = r.json()
            candidates = data.get("candidates") or []
            if not candidates:
                reason = (data.get("promptFeedback") or {}).get("blockReason", "EMPTY_CANDIDATES")
                raise RuntimeError(f"Gemini fallback returned no candidates ({reason})")
            parts = ((candidates[0].get("content") or {}).get("parts")) or []
            text = "".join(str(p.get("text", "")) for p in parts if isinstance(p, dict))
            if not text:
                raise RuntimeError("Gemini fallback returned empty content parts")
            out = {"choices": [{"message": {"content": text}}]}
            telemetry.record_api_call(
                provider="gemini",
                model_id="gemini-2.5-flash",
                endpoint=url,
                task_type="cloud_fallback",
                key_slot="GEMINI_KEY_1",
                status_code=r.status_code,
                ok=True,
                latency_ms=(time.monotonic() - t0) * 1000.0,
                request_payload=body,
                response_payload=out,
            )
            return out

        raise RuntimeError(
            "NIM circuit open and no OPENROUTER_API_KEY or GEMINI_API_KEY fallback configured"
        )

    @staticmethod
    def to_jpeg_bytes(img_bytes: bytes) -> bytes:
        if img_bytes[:3] == b"\xff\xd8\xff":
            return img_bytes
        with Image.open(io.BytesIO(img_bytes)) as im:
            buf = io.BytesIO()
            im.convert("RGB").save(buf, format="JPEG", quality=85)
            return buf.getvalue()
