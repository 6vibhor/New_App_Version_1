"""Shared Pydantic v2 schemas for the Nalanda-Oxford Active Thinking Studio control plane."""

from __future__ import annotations

from enum import Enum
import math
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class Phase(str, Enum):
    INITIALIZING = "INITIALIZING"
    SPARRING = "SPARRING"
    PHASE_GATE = "PHASE_GATE"
    FINAL_SUBMISSION = "FINAL_SUBMISSION"
    MICRO_REPAIR = "MICRO_REPAIR"
    COMPLETED = "COMPLETED"


class MoveType(str, Enum):
    INTAKE_REPAIR = "INTAKE_REPAIR"
    FINAL_CALL_ACCEPT = "FINAL_CALL_ACCEPT"
    FINAL_CALL_CONFIRM_REQUIRED = "FINAL_CALL_CONFIRM_REQUIRED"
    ZOMBIE_CONFRONT = "ZOMBIE_CONFRONT"
    OBLIGATIONES_LOCK = "OBLIGATIONES_LOCK"
    SYMPY_REFUTE = "SYMPY_REFUTE"
    STUCK_LADDER = "STUCK_LADDER"
    SOCRATIC_PROBE = "SOCRATIC_PROBE"
    COUNTER_COLLISION = "COUNTER_COLLISION"
    STEELMAN_DEMAND = "STEELMAN_DEMAND"
    REDUCTIO_STRESS = "REDUCTIO_STRESS"
    PACKET_DELIVERY = "PACKET_DELIVERY"
    PURVAPAKSA_DEMAND = "PURVAPAKSA_DEMAND"
    EMPIRICAL_SHOCK = "EMPIRICAL_SHOCK"
    REDUCTIO_TARKA = "REDUCTIO_TARKA"
    SECOND_ORDER_BREAK = "SECOND_ORDER_BREAK"
    PLAIN_LANGUAGE_STRIP = "PLAIN_LANGUAGE_STRIP"
    FALSIFIER_DEMAND = "FALSIFIER_DEMAND"
    GUIDING_POINTER = "GUIDING_POINTER"


class ErrorCategory(str, Enum):
    """Unified cross-track error taxonomy for analytics and targeted remediation."""

    NONE = "none"
    ARITHMETIC_SLIP = "arithmetic_slip"
    SIGN_OR_FACTOR_ERROR = "sign_or_factor_error"
    UNIT_SCALE_MISMATCH = "unit_scale_mismatch"
    OFF_BY_ONE_BOUNDARY = "off_by_one_boundary"
    PARSE_ERROR = "parse_error"
    BARE_GUESS_NO_PROOF = "bare_guess_no_proof"
    MISSING_INVARIANT = "missing_invariant"
    UNPROVED_SYMMETRY = "unproved_symmetry"
    BASE_RATE_OR_INDEPENDENCE_FALLACY = "base_rate_or_independence_fallacy"
    LOGICAL_GAP = "logical_gap"
    FALSE_BELIEF = "false_belief"
    FLAWED_MENTAL_MODEL = "flawed_mental_model"
    ONTOLOGICAL_CATEGORY_MISTAKE = "ontological_category_mistake"
    CAUSE_VS_ENABLER = "cause_vs_enabler"
    ZOMBIE_PREMISE = "zombie_premise"
    NON_DIAGNOSTIC_EVIDENCE = "non_diagnostic_evidence"
    SMUGGLED_PREMISE = "smuggled_premise"
    UNFALSIFIABLE_HEDGING = "unfalsifiable_hedging"
    NON_MECE_TRIAGE = "non_mece_triage"
    STOCK_FLOW_ERROR = "stock_flow_error"
    CONSTRAINT_VIOLATION = "constraint_violation"
    DECOY_CHASE = "decoy_chase"
    MISSING_FORCED_SACRIFICE = "missing_forced_sacrifice"
    ADAPTATION_FAILURE = "adaptation_failure"
    PREMATURE_OFFER = "premature_offer"
    DEFENSIVE_ESCALATION = "defensive_escalation"
    APPEASEMENT_FOLD = "appeasement_fold"
    MECHANICAL_JARGON_GIMMICK = "mechanical_jargon_gimmick"
    BLIND_WALK_AWAY = "blind_walk_away"
    DIAGNOSTIC_MISREAD = "diagnostic_misread"
    EXECUTION_SLIP = "execution_slip"
    SELF_SABOTAGING_PREMISE = "self_sabotaging_premise"
    ONE_SIDED_LEDGER = "one_sided_ledger"
    THEORY_OVER_REALITY_DENIAL = "theory_over_reality_denial"
    QUANTITATIVE_ERROR = "quantitative_error"
    OTHER = "other"


class QuantDomain(str, Enum):
    FINANCE = "FINANCE"
    ECONOMICS = "ECONOMICS"
    GAME_THEORY = "GAME_THEORY"


class QuantClaimType(str, Enum):
    EQUATION = "EQUATION"
    INEQUALITY = "INEQUALITY"
    NPV_IRR = "NPV_IRR"
    ELASTICITY = "ELASTICITY"
    MARGINAL_EQ = "MARGINAL_EQ"
    NASH_EQ = "NASH_EQ"
    DOMINANCE = "DOMINANCE"


class QuantStatus(str, Enum):
    VERIFIED = "VERIFIED"
    REFUTED = "REFUTED"
    UNDECIDABLE = "UNDECIDABLE"


class QuantClaim(BaseModel):
    claim_id: str
    expression: str = ""
    expected_relation: Literal["==", ">", ">=", "<", "<=", "!="] = "=="
    claimed_value: float | str | None = None
    variables: dict[str, float] = Field(default_factory=dict)
    raw_excerpt: str = ""
    domain: QuantDomain | None = None
    claim_type: QuantClaimType | None = None
    lhs_expr: str | None = None
    comparator: Literal["==", "<", "<=", ">", ">="] | None = None
    rhs_expr: str | None = None
    cashflows: list[float] | None = None
    discount_rate: float | None = None
    claimed_npv: float | None = None
    claimed_irr: float | None = None
    demand_expr: str | None = None
    price_point: float | None = None
    claimed_elasticity: float | None = None
    tr_expr: str | None = None
    tc_expr: str | None = None
    claimed_q_star: float | None = None
    payoff_matrix: list[list[tuple[float, float]]] | None = None
    claimed_strategy: tuple[int, int] | None = None
    claimed_mixed_p: float | None = None
    claimed_mixed_q: float | None = None
    dominant_player: Literal[1, 2] | None = None
    dominant_action: int | None = None
    dominated_action: int | None = None
    tolerance: float = Field(1e-4, gt=0.0)

    @field_validator(
        "tolerance",
        "discount_rate",
        "claimed_npv",
        "claimed_irr",
        "price_point",
        "claimed_elasticity",
        "claimed_q_star",
        "claimed_mixed_p",
        "claimed_mixed_q",
    )
    @classmethod
    def _finite_scalar(cls, v: float | None) -> float | None:
        if v is not None and not math.isfinite(v):
            raise ValueError(f"Non-finite scalar value: {v}")
        return v

    @field_validator("cashflows")
    @classmethod
    def _finite_cashflows(cls, v: list[float] | None) -> list[float] | None:
        if v is not None and any(not math.isfinite(x) for x in v):
            raise ValueError("Non-finite value in cashflows")
        return v

    @field_validator("variables")
    @classmethod
    def _finite_variables(cls, v: dict[str, float]) -> dict[str, float]:
        for k, val in v.items():
            if not math.isfinite(val):
                raise ValueError(f"Non-finite variable '{k}': {val}")
        return v


class VerificationResult(BaseModel):
    claim_id: str
    status: QuantStatus
    computed: Any = None
    claimed: Any = None
    delta: float | None = None
    detail: str = ""


class QuantEvalResult(BaseModel):
    ran: bool = False
    status: Literal["SKIPPED", "VERIFIED", "REFUTED", "ERROR"] = "SKIPPED"
    computed_summary: str = ""
    details: list[dict[str, Any]] = Field(default_factory=list)


class IntakeSignal(BaseModel):
    """Always-on Lightning 30B semantic intake classification on every learner turn."""

    zombie_match_id: str | None = None
    obligation_conflict_id: str | None = None
    thesis_delta: Literal["advance", "stagnant", "retreat", "forfeit_attempt"] = "advance"
    stall_signal: bool = False
    exit_intent: bool = False
    rung4_transfer_passed: bool = False
    quant_claims: list[QuantClaim] = Field(default_factory=list)
    positio_candidate: str | None = None
    has_causal_mechanism: bool = True
    has_falsifier_attempt: bool = False
    jargon_density: float = Field(0.0, ge=0.0, le=1.0)
    error_category: str = "none"
    claim_summary: str = ""
    warrant_type: str = ""
    steelman_quality: float = Field(0.0, ge=0.0, le=1.0)
    falsifier_components_present: list[str] = Field(default_factory=list)
    learner_question_detected: bool = False


class AmmoSlice(BaseModel):
    slice_id: str
    kind: Literal["counter_evidence", "omitted_denominator", "reductio", "shock_test", "packet"]
    title: str
    content: str
    source_ref: str = ""
    used: bool = False


class ZombiePremise(BaseModel):
    zombie_id: str
    claim_verbatim: str
    tombstoned_turn: int
    refutation_ref: str
    resurrection_count: int = 0
    resolved: bool = False


class ObligationesLock(BaseModel):
    lock_id: str
    positio_verbatim: str
    trigger_reason: str
    start_turn: int
    remaining_turns: int
    active: bool = True


class ClosureGates(BaseModel):
    lint_passed: bool = False
    purvapaksa_steelman: bool = False
    empirical_collision: bool = False
    obligationes_bounded: bool = False
    falsifier_4part_valid: bool = False


class SealedConceptBlocklist(BaseModel):
    """Extracted from sealed rubric at Turn-0; never exposed to learner."""

    atomic_terms: list[str] = Field(default_factory=list)
    numeric_tokens: list[str] = Field(default_factory=list)
    canonical_expressions: list[str] = Field(default_factory=list)


class GapPointer(BaseModel):
    """Opaque pointer passed to Lightning 30B during MICRO_REPAIR without unsealing rubric."""

    gap_id: str
    gap_category: Literal[
        "missing_mechanism",
        "missing_falsifier",
        "omitted_denominator",
        "unaddressed_countercase",
        "causal_contradiction",
    ]
    learner_excerpt: str
    target_length_words: int = 15


class PackManifest(BaseModel):
    session_id: str
    mode: Literal["curriculum", "nalanda", "live_research"]
    unit_id: str | None = None
    topic_slug: str
    title: str
    epistemology_class: str = "empirical_policy"
    brief_path: str
    ammo_path: str
    rubric_path: str
    rubric_sha256: str
    blocklist: SealedConceptBlocklist = Field(default_factory=SealedConceptBlocklist)


class SessionState(BaseModel):
    session_id: str
    mode: Literal["curriculum", "nalanda", "live_research"]
    track: Literal["math_drill", "conundrum_spar", "master_conundrum_viva"] = "conundrum_spar"
    unit_id: str | None = None
    topic_slug: str
    title: str
    epistemology_class: str = "empirical_policy"
    state: Literal["initializing", "active", "phase_gating", "grading", "completed", "failed"] = "active"
    phase: Phase = Phase.SPARRING
    active_job_id: str | None = None
    version: int = 1
    turn_index: int = 0
    stuck_rung: int = 0
    rung4_transfer_passed: bool = False
    packets_used: int = 0
    max_packets: int = 2
    micro_repair_count: int = 0
    max_micro_repairs: int = 2
    zombie_confront_count: int = 0
    last_moves: list[str] = Field(default_factory=list)
    recent_learner_turns: list[str] = Field(default_factory=list)
    epistemic_ledger_digest: str = ""
    rolling_turn_embeddings: list[list[float]] = Field(default_factory=list)
    zombies: list[ZombiePremise] = Field(default_factory=list)
    obligationes_locks: list[ObligationesLock] = Field(default_factory=list)
    ammo_slices: list[AmmoSlice] = Field(default_factory=list)
    closure_gates: ClosureGates = Field(default_factory=ClosureGates)
    blocklist: SealedConceptBlocklist = Field(default_factory=SealedConceptBlocklist)
    rubric_sha256: str = ""
    brief_path: str = ""
    ammo_path: str = ""
    rubric_path: str = ""
    requires_forfeit_confirm: bool = False

    @field_validator("rolling_turn_embeddings")
    @classmethod
    def _cap_rolling_embeddings(cls, v: list[list[float]]) -> list[list[float]]:
        return v[-3:]


class TransitionDecision(BaseModel):
    tier: Literal["P0", "P1", "P2", "P3", "P4", "P5", "P6"]
    move: MoveType
    ammo_slice: AmmoSlice | None = None
    requires_forfeit_confirm: bool = False
    stuck_rung: int = 0
    sympy_attachment: str | None = None
    zombie_id: str | None = None
    lock_id: str | None = None
    intake_lint_reason: str | None = None
    prompt_directive: str = ""
    lens_target: str = ""
    socratic_template: str = ""


class LintResult(BaseModel):
    passed: bool
    reasons: list[str] = Field(default_factory=list)
    word_count: int = 0
    question_count: int = 0
    cleaned_text: str = ""


class InvariantJudgment(BaseModel):
    invariant_id: str = ""
    invariant: str
    verdict: Literal["PASS", "FAIL"]
    gatekeeper: bool = True
    evidence_quote: str = ""
    repair_demand: str = ""
    gap_pointer: GapPointer | None = None


class RubricAuditResult(BaseModel):
    overall_pass: bool = False
    fail_closed: bool = False
    zombie_premises_detected: list[str] = Field(default_factory=list)
    invariants: list[InvariantJudgment] = Field(default_factory=list)
    transfer_law: str = ""
    broken_operation: str = ""
    predictions: list[dict[str, Any]] = Field(default_factory=list)
    post_mortem: dict[str, Any] = Field(default_factory=dict)
    transfer_law_details: dict[str, Any] = Field(default_factory=dict)
    dimension_scores: dict[str, float] = Field(default_factory=dict)
    error_categories: list[str] = Field(default_factory=list)
    quant_audit: QuantEvalResult | None = None
    grader_override_applied: bool = False
    confidence_flags: list[str] = Field(default_factory=list)

    @field_validator("dimension_scores")
    @classmethod
    def _finite_dimension_scores(cls, v: dict[str, float]) -> dict[str, float]:
        for k, val in v.items():
            if not math.isfinite(val):
                raise ValueError(f"Non-finite dimension score '{k}': {val}")
        return v


class TurnRequest(BaseModel):
    client_turn_id: str
    message: str
    request_packet: bool = False
    confirm_forfeit: bool = False


class TurnResponse(BaseModel):
    session_id: str
    turn_index: int
    phase: str
    move_selected: str
    tutor_message: str
    hud: dict[str, Any]
    sympy_audit: dict[str, Any]
    latency_ms: int


class RunRequest(BaseModel):
    run_type: Literal["turn0_start", "phase_gate", "final_grade"]
    idempotency_key: str
    mode: Literal["curriculum", "nalanda", "live_research"] = "curriculum"
    unit_id: str | None = None
    conundrum_prompt: str | None = None
    session_id: str | None = None
    final_thesis: str | None = None
    falsifier: str | None = None
    allow_unresolved_gap: bool = False
    force_regenerate: bool = False


class MathSubmitRequest(BaseModel):
    exercise_id: str
    answer_expr: str = ""
    steps_text: str = ""
    handwritten_image_b64: str | None = None


class AnswerAttemptRecord(BaseModel):
    """Persisted learner attempt record across any track."""

    attempt_id: str
    session_id: str
    unit_id: str | None = None
    track: str
    question_id: str
    attempt_no: int = Field(1, ge=1)
    submitted_answer: str = ""
    is_correct: bool = False
    score: float = Field(0.0, ge=0.0, le=1.0)
    error_category: str = ErrorCategory.NONE.value
    hints_used: int = Field(0, ge=0)
    time_spent_ms: int = Field(0, ge=0)
    canonical_answer_hash: str = ""
    rubric_id: str = ""
    dimension_scores: dict[str, float] = Field(default_factory=dict)
    diagnostic_summary: str = ""
    timestamp: str = ""

    @field_validator("score")
    @classmethod
    def _finite_score(cls, v: float) -> float:
        if not math.isfinite(v):
            raise ValueError(f"Non-finite score: {v}")
        return v

    @field_validator("dimension_scores")
    @classmethod
    def _finite_dimension_scores(cls, v: dict[str, float]) -> dict[str, float]:
        for k, val in v.items():
            if not math.isfinite(val):
                raise ValueError(f"Non-finite dimension score '{k}': {val}")
        return v


class CanonicalAnswerKey(BaseModel):
    """Canonical answer key and verification metadata for deterministic grading."""

    key_id: str
    track: str
    unit_id: str | None = None
    question_id: str
    canonical_answer: str
    answer_type: str = "symbolic"
    free_symbols: list[str] = Field(default_factory=list)
    tolerance: float = Field(1e-4, gt=0.0)
    canonical_hash: str = ""
    verification_method: str = "sympy"
    solution_steps: list[str] = Field(default_factory=list)
    hint_ladder: list[str] = Field(default_factory=list)
    blocklist: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: str = ""
    updated_at: str = ""

    @field_validator("tolerance")
    @classmethod
    def _finite_tolerance(cls, v: float) -> float:
        if not math.isfinite(v):
            raise ValueError(f"Non-finite tolerance: {v}")
        return v


class SealedRubricRecord(BaseModel):
    """Registered sealed rubric metadata stored in the rubric registry."""

    rubric_id: str
    track: str
    unit_id: str | None = None
    question_id: str | None = None
    version: int = Field(1, ge=1)
    rubric_sha256: str
    sealed_b64: str = ""
    rubric_json: str = "{}"
    blocklist: dict[str, Any] = Field(default_factory=dict)
    invariant_count: int = Field(0, ge=0)
    gatekeeper_count: int = Field(0, ge=0)
    process_count: int = Field(0, ge=0)
    created_at: str = ""
    updated_at: str = ""


class UnitMasterySummary(BaseModel):
    """Decay-adjusted mastery summary for a single curriculum unit."""

    unit_id: str
    title: str = ""
    domain: str = ""
    total_attempts: int = 0
    correct_attempts: int = 0
    accuracy_rate: float = 0.0
    average_score: float = 0.0
    mastery_score: float = 0.0
    mastery_tier: Literal["unattempted", "novice", "developing", "proficient", "mastered"] = "unattempted"
    trend_delta: float = 0.0
    avg_hints_used: float = 0.0
    last_attempted_at: str | None = None
    top_error_categories: list[dict[str, Any]] = Field(default_factory=list)


class DomainMasterySummary(BaseModel):
    """Aggregated mastery summary for a curriculum domain or standalone track."""

    domain: str
    unit_count: int = 0
    attempted_unit_count: int = 0
    total_attempts: int = 0
    correct_attempts: int = 0
    accuracy_rate: float = 0.0
    mastery_score: float = 0.0
    mastery_tier: Literal["unattempted", "novice", "developing", "proficient", "mastered"] = "unattempted"
    trend_delta: float = 0.0
    top_error_categories: list[dict[str, Any]] = Field(default_factory=list)


class WeakSpotItem(BaseModel):
    """Ranked remediation target with lowest mastery / highest error rate."""

    target_type: Literal["unit", "question"] = "unit"
    unit_id: str | None = None
    question_id: str | None = None
    track: str = ""
    title: str = ""
    domain: str = ""
    total_attempts: int = 0
    correct_attempts: int = 0
    error_rate: float = 0.0
    mastery_score: float = 0.0
    dominant_error_category: str = ErrorCategory.NONE.value
    last_attempted_at: str | None = None


class ErrorTaxonomyBucket(BaseModel):
    """Aggregated frequency bucket for a single error taxonomy category."""

    error_category: str
    count: int = 0
    share: float = 0.0
    tracks: list[str] = Field(default_factory=list)
    example_unit_ids: list[str] = Field(default_factory=list)
    last_seen_at: str | None = None


class MasteryAnalyticsOverview(BaseModel):
    """Comprehensive cross-track mastery and error-taxonomy analytics rollup."""

    total_attempts: int = 0
    correct_attempts: int = 0
    accuracy_rate: float = 0.0
    average_score: float = 0.0
    decay_adjusted_mastery: float = 0.0
    recent_trend_delta: float = 0.0
    per_track_breakdown: dict[str, dict[str, Any]] = Field(default_factory=dict)
    domain_mastery: list[DomainMasterySummary] = Field(default_factory=list)
    weak_spots: list[WeakSpotItem] = Field(default_factory=list)
    error_taxonomy: list[ErrorTaxonomyBucket] = Field(default_factory=list)
