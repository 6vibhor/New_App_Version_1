"""Team 2 Content Curation QA: SymPy problem set validation, zero-leak firewall, OCR API, and Team 2 contracts."""

from __future__ import annotations

import asyncio
import base64
import io
import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.config import settings
from backend.math_drill_engine import (
    _verify_exercise_candidates,
    sanitize_exercises_for_client,
    save_session_exercises,
    submit_math_exercise,
)
from backend.nemotron_control_plane.models import Phase, SessionState
from backend.nemotron_control_plane.storage import StateStore
from backend.rag_store import BookRAGStore
from backend.server import create_app
from tests.conftest import require_or_skip


# ── Helpers ──────────────────────────────────────────────────────────────────


def _make_png_b64() -> str:
    img = Image.new("RGB", (32, 32), color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _get_hints(ex: dict[str, Any]) -> list[Any]:
    """Return the exercise's Socratic hints list across supported Team 2 field names."""
    for key in ("hint_ladder", "hints", "socratic_hints"):
        val = ex.get(key)
        if isinstance(val, list):
            return val
    return []


_DIFFICULTY_TIER_MAP: dict[str, int] = {
    "foundational": 1,
    "easy": 1,
    "computational": 2,
    "medium": 2,
    "edge_case": 3,
    "trap": 3,
    "hard": 3,
    "synthesis": 4,
}


def _difficulty_rank(val: Any) -> int:
    """Normalize integer or string difficulty tiers to an ordinal integer rank."""
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return int(val)
    text = str(val).strip().lower()
    if text.isdigit():
        return int(text)
    if text in _DIFFICULTY_TIER_MAP:
        return _DIFFICULTY_TIER_MAP[text]
    raise AssertionError(f"Unrecognized difficulty tier: {val!r}")


class _MockDrillRouter:
    """Deterministic async ModelRouter stub for math drill submission and OCR tests."""

    def __init__(self, *, leaky_diagnosis_token: str = "6*x + 4") -> None:
        from backend.nemotron_control_plane.router import SingleAccountAIMDScheduler

        self.scheduler = SingleAccountAIMDScheduler(max_rpm=32)
        self.proxy = type("_P", (), {"close": staticmethod(lambda: asyncio.sleep(0))})()
        self.leaky_diagnosis_token = leaky_diagnosis_token

    async def dispatch_chat(self, *, task_type: str, messages: list[dict[str, Any]], **kwargs: Any) -> dict[str, Any]:
        content = messages[-1]["content"]
        if isinstance(content, list):
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "steps_markdown": "Differentiate term-by-term: $\\frac{d}{dx}(3x^2) = 6x$.",
                                    "answer_sympy": "6*x",
                                    "ocr_confidence": "high",
                                    "uncertain_spans": [],
                                }
                            )
                        }
                    }
                ]
            }
        # Deliberately include the canonical answer to verify Attempt 1 redaction firewall
        return {
            "choices": [
                {
                    "message": {
                        "content": (
                            f"**DIAGNOSIS:** You dropped a factor; the answer should be {self.leaky_diagnosis_token}!\n"
                            "**THE SHARP QUESTION:** Which derivative rule governs the quadratic term?"
                        )
                    }
                }
            ]
        }

    async def embed_batch(self, inputs: list[str], **kwargs: Any) -> list[list[float]]:
        return [[0.1] * 16 for _ in inputs]


def _make_store_and_session(tmp_path: Path, session_id: str = "sess_ps_1") -> tuple[StateStore, SessionState]:
    store = StateStore(
        sqlite_path=tmp_path / "catalog.sqlite",
        private_dir=tmp_path / "private",
        obsidian_vault_path=tmp_path / "ObsidianVault",
    )
    sess = SessionState(
        session_id=session_id,
        mode="curriculum",
        track="math_drill",
        unit_id=None,
        topic_slug="calculus_drill",
        title="Calculus Drill",
        epistemology_class="formal_procedural",
        state="active",
        phase=Phase.SPARRING,
    )
    return store, sess


def _make_escalating_exercises(count: int) -> list[dict[str, Any]]:
    """Build up to 8 valid SymPy-verified exercises across escalating difficulty tiers."""
    pool = [
        {
            "exercise_id": "ex_1",
            "kind": "foundational",
            "difficulty": 1,
            "prompt_md": "Differentiate $3x^2 + 4x - 5$.",
            "answer_type": "symbolic",
            "variables": {},
            "free_symbols": ["x"],
            "canonical_answer": "6*x + 4",
            "step_by_step_key": "Step 1: Apply power rule to 3x^2 -> 6x. Step 2: d/dx(4x) = 4, d/dx(-5) = 0. Result: 6*x + 4.",
            "hint_ladder": [
                "Recall the power rule: d/dx(x^n) = n*x^(n-1).",
                "Differentiate each term separately and drop the constant term.",
            ],
        },
        {
            "exercise_id": "ex_2",
            "kind": "foundational",
            "difficulty": 1,
            "prompt_md": "Evaluate $\\int_0^2 3x^2\\,dx$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "8",
            "step_by_step_key": "Step 1: Antiderivative of 3x^2 is x^3. Step 2: Evaluate F(2) - F(0) = 2^3 - 0^3 = 8.",
            "hint_ladder": [
                "Find an antiderivative F(x) whose derivative is 3x^2.",
                "Apply the Fundamental Theorem of Calculus between x=0 and x=2.",
            ],
        },
        {
            "exercise_id": "ex_3",
            "kind": "computational",
            "difficulty": 2,
            "prompt_md": "Expand and simplify $(x + 1)^2$.",
            "answer_type": "symbolic",
            "variables": {},
            "free_symbols": ["x"],
            "canonical_answer": "x**2 + 2*x + 1",
            "step_by_step_key": "Step 1: Multiply (x+1)(x+1) using FOIL. Step 2: Combine middle terms x + x = 2x.",
            "hint_ladder": [
                "Write the square as a product of two binomials.",
                "Remember the cross term when multiplying two binomials.",
            ],
        },
        {
            "exercise_id": "ex_4",
            "kind": "computational",
            "difficulty": 2,
            "prompt_md": "Derive $\\frac{d}{dx}\\ln(x^2 + 1)$.",
            "answer_type": "symbolic",
            "variables": {},
            "free_symbols": ["x"],
            "canonical_answer": "2*x/(x**2 + 1)",
            "step_by_step_key": "Step 1: Let u = x^2 + 1, so du/dx = 2x. Step 2: By chain rule, d/dx ln(u) = u'/u.",
            "hint_ladder": [
                "Identify the inner function u(x) inside the natural logarithm.",
                "Multiply 1/u(x) by the derivative u'(x) via the chain rule.",
            ],
        },
        {
            "exercise_id": "ex_5",
            "kind": "edge_case",
            "difficulty": 3,
            "prompt_md": "Find the domain of $\\sqrt{3 - x} + \\sqrt{x - 1}$ as an interval.",
            "answer_type": "interval",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "[1, 3]",
            "step_by_step_key": "Step 1: Require 3 - x >= 0 => x <= 3. Step 2: Require x - 1 >= 0 => x >= 1. Intersection: [1, 3].",
            "hint_ladder": [
                "Both radicands under square roots must be non-negative simultaneously.",
                "Intersect the two half-line inequalities and check endpoint inclusion.",
            ],
        },
        {
            "exercise_id": "ex_6",
            "kind": "trap",
            "difficulty": 3,
            "prompt_md": "Find the set of real solutions to $x^2 - 3x + 2 = 0$.",
            "answer_type": "set",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "{1, 2}",
            "step_by_step_key": "Step 1: Factor x^2 - 3x + 2 = (x - 1)(x - 2). Step 2: Zero product property gives roots {1, 2}.",
            "hint_ladder": [
                "Factor the quadratic into two linear terms (x - a)(x - b).",
                "Check that the sum of roots is 3 and product is 2.",
            ],
        },
        {
            "exercise_id": "ex_7",
            "kind": "synthesis",
            "difficulty": 4,
            "prompt_md": "Compute $\\frac{d}{dx}(x e^x)$.",
            "answer_type": "symbolic",
            "variables": {},
            "free_symbols": ["x"],
            "canonical_answer": "(x + 1)*exp(x)",
            "step_by_step_key": "Step 1: Product rule: d/dx(x)*e^x + x*d/dx(e^x). Step 2: Factor e^x to get (x + 1)*exp(x).",
            "hint_ladder": [
                "Apply the product rule (fg)' = f'g + fg'.",
                "Factor out the common exponential term after differentiating.",
            ],
        },
        {
            "exercise_id": "ex_8",
            "kind": "synthesis",
            "difficulty": 4,
            "prompt_md": "Evaluate $\\int_0^{\\pi} \\sin(x)\\,dx$.",
            "answer_type": "numeric",
            "variables": {},
            "free_symbols": [],
            "canonical_answer": "2",
            "step_by_step_key": "Step 1: Antiderivative of sin(x) is -cos(x). Step 2: Evaluate -cos(pi) - (-cos(0)) = 1 + 1 = 2.",
            "hint_ladder": [
                "Watch the sign on the antiderivative of sin(x).",
                "Evaluate -cos(x) carefully at the upper bound pi and lower bound 0.",
            ],
        },
    ]
    return [dict(item) for item in pool[:count]]


# ── Baseline-Active Tests ────────────────────────────────────────────────────


class TestVerifyExerciseCandidates:
    """SymPy validation of candidate exercises via `_verify_exercise_candidates`."""

    def test_accepts_valid_symbolic_numeric_interval_and_set(self) -> None:
        raw = [
            {
                "exercise_id": "ex_sym",
                "kind": "computational",
                "prompt_md": "Differentiate $3x^2 + 4x$.",
                "answer_type": "symbolic",
                "variables": {},
                "free_symbols": ["x"],
                "canonical_answer": "6*x + 4",
                "step_by_step_key": "Power rule yields 6*x + 4.",
            },
            {
                "exercise_id": "ex_num",
                "kind": "computational",
                "prompt_md": "Compute $\\int_0^2 3x^2\\,dx$.",
                "answer_type": "numeric",
                "variables": {},
                "free_symbols": [],
                "canonical_answer": "8",
                "step_by_step_key": "x^3 evaluated from 0 to 2 is 8.",
            },
            {
                "exercise_id": "ex_iv",
                "kind": "edge_case",
                "prompt_md": "Find the closed interval $[1, 3]$.",
                "answer_type": "interval",
                "variables": {},
                "free_symbols": [],
                "canonical_answer": "[1, 3]",
                "step_by_step_key": "Intersection of x >= 1 and x <= 3.",
            },
            {
                "exercise_id": "ex_set",
                "kind": "derivation",
                "prompt_md": "Solve $x^2 - 3x + 2 = 0$.",
                "answer_type": "set",
                "variables": {},
                "free_symbols": [],
                "canonical_answer": "{1, 2}",
                "step_by_step_key": "Factor (x-1)(x-2)=0 -> {1, 2}.",
            },
        ]
        verified, errors = _verify_exercise_candidates(raw)
        assert errors == []
        assert len(verified) == 4
        assert [e["answer_type"] for e in verified] == ["symbolic", "numeric", "interval", "set"]
        for ex in verified:
            assert ex["attempts"] == 0
            assert ex["solved"] is False

    def test_rejects_malformed_canonical_answers_with_structured_errors(self) -> None:
        malformed = [
            {
                "exercise_id": "bad_eq",
                "prompt_md": "Solve for x.",
                "answer_type": "symbolic",
                "free_symbols": ["x"],
                "canonical_answer": "x = 2",
            },
            {
                "exercise_id": "bad_garbage",
                "prompt_md": "Compute expression.",
                "answer_type": "symbolic",
                "free_symbols": ["x"],
                "canonical_answer": "((not valid math +++",
            },
            {
                "exercise_id": "bad_empty",
                "prompt_md": "Compute value.",
                "answer_type": "numeric",
                "free_symbols": [],
                "canonical_answer": "",
            },
            {
                "exercise_id": "bad_unsafe",
                "prompt_md": "Unsafe payload.",
                "answer_type": "symbolic",
                "free_symbols": ["x"],
                "canonical_answer": "__import__('os').system('echo pwn')",
            },
        ]
        verified, errors = _verify_exercise_candidates(malformed)
        assert verified == []
        assert len(errors) == 4
        joined = "\n".join(errors)
        for ex_id in ("bad_eq", "bad_garbage", "bad_empty", "bad_unsafe"):
            assert ex_id in joined


class TestSanitizeExercisesZeroLeakFirewall:
    """Zero-leak firewall checks for `sanitize_exercises_for_client`."""

    def test_strips_answers_before_two_attempts_and_reveals_when_unlocked(self) -> None:
        exercises = [
            {"exercise_id": "ex_0", "canonical_answer": "6*x + 4", "step_by_step_key": "key0", "attempts": 0, "solved": False},
            {"exercise_id": "ex_1", "canonical_answer": "8", "step_by_step_key": "key1", "attempts": 1, "solved": False},
            {"exercise_id": "ex_2", "canonical_answer": "3", "step_by_step_key": "key2", "attempts": 2, "solved": False},
            {"exercise_id": "ex_3", "canonical_answer": "5", "step_by_step_key": "key3", "attempts": 1, "solved": True},
        ]
        sanitized = sanitize_exercises_for_client(exercises)

        # Locked: attempts < 2 and solved == False
        for locked_row in (sanitized[0], sanitized[1]):
            assert locked_row["solution_unlocked"] is False
            assert "canonical_answer" not in locked_row
            assert "step_by_step_key" not in locked_row

        # Unlocked: attempts >= 2
        assert sanitized[2]["solution_unlocked"] is True
        assert sanitized[2]["canonical_answer"] == "3"
        assert sanitized[2]["step_by_step_key"] == "key2"

        # Unlocked: solved == True
        assert sanitized[3]["solution_unlocked"] is True
        assert sanitized[3]["canonical_answer"] == "5"
        assert sanitized[3]["step_by_step_key"] == "key3"


class TestSubmitMathExerciseEndToEnd:
    """End-to-end verification and 2-attempt zero-leak firewall in `submit_math_exercise`."""

    @pytest.mark.asyncio
    async def test_equivalent_algebraic_numeric_interval_and_set_forms(self, tmp_path: Path) -> None:
        store, sess = _make_store_and_session(tmp_path, session_id="sess_equiv")
        router = _MockDrillRouter()
        await store.start()
        try:
            await store.create_session(sess)
            exercises = [
                {
                    "exercise_id": "ex_sym_1",
                    "kind": "computational",
                    "prompt_md": "Differentiate $3x^2 + 4x$.",
                    "answer_type": "symbolic",
                    "variables": {},
                    "free_symbols": ["x"],
                    "canonical_answer": "6*x + 4",
                    "step_by_step_key": "Power rule -> 6*x + 4.",
                    "attempts": 0,
                    "solved": False,
                },
                {
                    "exercise_id": "ex_sym_2",
                    "kind": "computational",
                    "prompt_md": "Expand $(x+1)^2$.",
                    "answer_type": "symbolic",
                    "variables": {},
                    "free_symbols": ["x"],
                    "canonical_answer": "x**2 + 2*x + 1",
                    "step_by_step_key": "Binomial expansion -> x**2 + 2*x + 1.",
                    "attempts": 0,
                    "solved": False,
                },
                {
                    "exercise_id": "ex_num",
                    "kind": "computational",
                    "prompt_md": "Evaluate $1/4$.",
                    "answer_type": "numeric",
                    "variables": {},
                    "free_symbols": [],
                    "canonical_answer": "0.25",
                    "step_by_step_key": "1/4 = 0.25.",
                    "attempts": 0,
                    "solved": False,
                },
                {
                    "exercise_id": "ex_iv",
                    "kind": "edge_case",
                    "prompt_md": "Domain interval.",
                    "answer_type": "interval",
                    "variables": {},
                    "free_symbols": [],
                    "canonical_answer": "[1, 3]",
                    "step_by_step_key": "Closed interval [1, 3].",
                    "attempts": 0,
                    "solved": False,
                },
                {
                    "exercise_id": "ex_set",
                    "kind": "derivation",
                    "prompt_md": "Roots set.",
                    "answer_type": "set",
                    "variables": {},
                    "free_symbols": [],
                    "canonical_answer": "{1, 2}",
                    "step_by_step_key": "Roots are 1 and 2.",
                    "attempts": 0,
                    "solved": False,
                },
            ]
            save_session_exercises(store, sess.session_id, exercises)

            submissions = [
                ("ex_sym_1", "2*(3*x + 2)"),
                ("ex_sym_2", "(x + 1)**2"),
                ("ex_num", "0.25005"),
                ("ex_iv", "[1, 6/2]"),
                ("ex_set", "{2, 1}"),
            ]
            last_res: dict[str, Any] = {}
            for ex_id, ans in submissions:
                last_res = await submit_math_exercise(
                    router=router,  # type: ignore[arg-type]
                    store=store,
                    sess=sess,
                    exercise_id=ex_id,
                    answer_expr=ans,
                )
                assert last_res["passed"] is True, f"{ex_id} failed for equivalent input {ans!r}: {last_res}"
                assert last_res["solved"] is True
                assert last_res["unlocked_solution"] is not None

            assert last_res["all_solved"] is True
        finally:
            await store.stop()

    @pytest.mark.asyncio
    async def test_attempt1_no_leak_and_attempt2_unlocks_solution(self, tmp_path: Path) -> None:
        store, sess = _make_store_and_session(tmp_path, session_id="sess_firewall")
        router = _MockDrillRouter(leaky_diagnosis_token="6*x + 4")
        await store.start()
        try:
            await store.create_session(sess)
            exercises = [
                {
                    "exercise_id": "ex_1",
                    "kind": "computational",
                    "prompt_md": "Differentiate $3x^2 + 4x$.",
                    "answer_type": "symbolic",
                    "variables": {},
                    "free_symbols": ["x"],
                    "canonical_answer": "6*x + 4",
                    "step_by_step_key": "Apply power rule to get 6*x + 4.",
                    "attempts": 0,
                    "solved": False,
                }
            ]
            save_session_exercises(store, sess.session_id, exercises)

            # Attempt 1 wrong: must NOT leak canonical_answer in diagnosis or sympy_detail
            res1 = await submit_math_exercise(
                router=router,  # type: ignore[arg-type]
                store=store,
                sess=sess,
                exercise_id="ex_1",
                answer_expr="3*x + 4",
                steps_text="d/dx(3x^2) = 3x",
            )
            assert res1["passed"] is False
            assert res1["attempts"] == 1
            assert res1["unlocked_solution"] is None
            assert "6*x + 4" not in res1["diagnosis"]
            assert "6*x + 4" not in res1["sympy_detail"]

            # Attempt 2 wrong: unlocks canonical_answer and step_by_step_key
            res2 = await submit_math_exercise(
                router=router,  # type: ignore[arg-type]
                store=store,
                sess=sess,
                exercise_id="ex_1",
                answer_expr="9*x",
                steps_text="d/dx(3x^2) = 9x",
            )
            assert res2["passed"] is False
            assert res2["attempts"] == 2
            assert res2["unlocked_solution"] is not None
            assert res2["unlocked_solution"]["canonical_answer"] == "6*x + 4"
            assert res2["unlocked_solution"]["step_by_step_key"] == "Apply power rule to get 6*x + 4."
        finally:
            await store.stop()


class TestOcrTranscribeEndpoint:
    """`POST /api/ocr/transcribe` input validation and mocked Vision OCR success."""

    def test_ocr_transcribe_validation_and_valid_png(self, tmp_path: Path) -> None:
        pdir = tmp_path / "private"
        store = StateStore(
            sqlite_path=tmp_path / "catalog.sqlite",
            private_dir=pdir,
            obsidian_vault_path=tmp_path / "ObsidianVault",
        )
        rag = BookRAGStore(
            sqlite_path=tmp_path / "catalog.sqlite",
            lancedb_dir=tmp_path / "library.lancedb",
            embed_dim=16,
        )
        router = _MockDrillRouter()
        app = create_app(store=store, rag=rag, router=router, private_dir=pdir)  # type: ignore[arg-type]

        with TestClient(app) as client:
            headers = {
                "Host": f"127.0.0.1:{settings.studio_port}",
                "Authorization": f"Bearer {app.state.auth_secret}",
                "Sec-Fetch-Site": "same-origin",
            }
            valid_png = _make_png_b64()

            # 1. Empty list -> 400
            r_empty = client.post("/api/ocr/transcribe", json={"images_b64": []}, headers=headers)
            assert r_empty.status_code == 400

            # 2. > 6 pages -> 400
            r_too_many = client.post("/api/ocr/transcribe", json={"images_b64": [valid_png] * 7}, headers=headers)
            assert r_too_many.status_code == 400

            # 3. Invalid base64 -> 400
            r_bad_b64 = client.post(
                "/api/ocr/transcribe",
                json={"images_b64": ["!!!not-valid-base64!!!"]},
                headers=headers,
            )
            assert r_bad_b64.status_code == 400

            # 4. Valid PNG with mocked router -> 200
            r_ok = client.post("/api/ocr/transcribe", json={"images_b64": [valid_png]}, headers=headers)
            assert r_ok.status_code == 200
            body = r_ok.json()
            assert body["answer_expr"] == "6*x"
            assert "6x" in body["steps_text"]
            assert "6*x" in body["transcribed_text"]


# ── Team 2 Contract Tests ────────────────────────────────────────────────────


@pytest.mark.team2_contract
def test_team2_multi_problem_set_cardinality_and_difficulty_ordering() -> None:
    """Team 2 contract: 4-8 SymPy-verified problems survive without silent truncation at 4, preserving difficulty order."""
    six_raw = _make_escalating_exercises(6)
    eight_raw = _make_escalating_exercises(8)
    # Pass a deterministically shuffled copy to ensure difficulty ordering is genuinely enforced
    shuffled_8 = [eight_raw[i] for i in (6, 2, 7, 0, 5, 3, 1, 4)]

    verified_6, errors_6 = _verify_exercise_candidates(six_raw)
    verified_8, errors_8 = _verify_exercise_candidates(shuffled_8)

    require_or_skip(
        len(verified_6) == 6,
        "Team 2: _verify_exercise_candidates must allow 4-8 problems per unit without silent truncation at 4",
    )

    assert errors_6 == []
    assert errors_8 == []
    assert len(verified_6) == 6
    assert 6 <= len(verified_8) <= 8
    assert len({e["exercise_id"] for e in verified_8}) == len(verified_8)
    assert {e["exercise_id"] for e in verified_8}.issubset({f"ex_{i}" for i in range(1, 9)})

    # Verify escalating difficulty ordering is enforced across integer or string difficulty tiers
    if all("difficulty" in e for e in verified_8):
        diffs = [_difficulty_rank(e["difficulty"]) for e in verified_8]
        assert diffs == sorted(diffs), f"Expected non-decreasing difficulty ordering, got {diffs}"


@pytest.mark.team2_contract
def test_team2_socratic_hint_ladders_and_zero_leak() -> None:
    """Team 2 contract: exercises carry >=2 progressive non-leaking hints, real derivation keys, and clean client gating."""
    raw = _make_escalating_exercises(4)
    verified, errors = _verify_exercise_candidates(raw)
    assert errors == []

    has_hints = all(len(_get_hints(e)) >= 2 for e in verified)
    require_or_skip(
        has_hints,
        "Team 2: Socratic hint_ladder/hints (>=2 progressive hints per problem) preservation and client gating not yet merged",
    )

    for ex in verified:
        hints = _get_hints(ex)
        canonical = str(ex["canonical_answer"])
        assert len(hints) >= 2
        for h in hints:
            assert canonical not in str(h), f"Hint leaked canonical_answer {canonical!r}: {h!r}"
        step_key = str(ex.get("step_by_step_key") or "").strip()
        assert not step_key.startswith("Canonical answer:"), "step_by_step_key must contain actual derivation steps"
        assert len(step_key.split()) >= 6

    # Negative test 1: leaking hint containing canonical_answer must be rejected or redacted
    leaking_ex = dict(
        raw[0],
        exercise_id="ex_leak_hint",
        hint_ladder=[
            f"The final expression is {raw[0]['canonical_answer']}.",
            "Check each term carefully.",
        ],
    )
    v_leak, err_leak = _verify_exercise_candidates([leaking_ex])
    if v_leak:
        for h in _get_hints(v_leak[0]):
            assert raw[0]["canonical_answer"] not in str(h), f"Leaking hint was not redacted: {h!r}"
    else:
        assert err_leak, "Rejected leaking-hint exercise must report a validation error"

    # Negative test 2: placeholder step_by_step_key ("" or "Canonical answer: ...") must be rejected
    for idx, bad_key in enumerate(("", f"Canonical answer: {raw[0]['canonical_answer']}")):
        placeholder_ex = dict(
            raw[0],
            exercise_id=f"ex_placeholder_key_{idx}",
            step_by_step_key=bad_key,
        )
        v_ph, err_ph = _verify_exercise_candidates([placeholder_ex])
        assert v_ph == [] and err_ph, (
            f"Placeholder step_by_step_key={bad_key!r} must be rejected, got verified={v_ph!r}"
        )

    # Client sanitization must progressively expose hints across attempts=0 vs attempts=1 without leaking answers
    attempted_0 = [dict(e, attempts=0, solved=False) for e in verified]
    attempted_1 = [dict(e, attempts=1, solved=False) for e in verified]
    sanitized_0 = sanitize_exercises_for_client(attempted_0)
    sanitized_1 = sanitize_exercises_for_client(attempted_1)

    for row0, row1, orig in zip(sanitized_0, sanitized_1, verified):
        assert row0["solution_unlocked"] is False
        assert row1["solution_unlocked"] is False
        assert "canonical_answer" not in row0 and "canonical_answer" not in row1
        assert "step_by_step_key" not in row0 and "step_by_step_key" not in row1

        hints_0 = _get_hints(row0)
        hints_1 = _get_hints(row1)
        for h in hints_0 + hints_1:
            assert orig["canonical_answer"] not in str(h)

        assert len(hints_1) >= 1, "At least one Socratic hint must be exposed at attempts=1"
        assert len(hints_1) > len(hints_0), (
            f"Expected progressive hint exposure across attempts=0 ({len(hints_0)}) vs attempts=1 ({len(hints_1)})"
        )
