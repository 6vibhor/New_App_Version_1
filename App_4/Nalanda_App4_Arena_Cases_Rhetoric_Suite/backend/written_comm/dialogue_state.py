#!/usr/bin/env python3
"""Deterministic Latent Counterpart State Machine for Practicing Written Communication."""
import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VALID_GAMES: Tuple[str, ...] = (
    "G01", "G02", "G03", "G04", "G05", "G06",
    "G07", "G08", "G09", "G10", "G11", "G12",
)
VALID_TIERS: Tuple[str, ...] = ("T1", "T2", "T3", "T4")
VALID_POWERS: Tuple[str, ...] = ("P1", "P2", "P3", "P4", "P5")
VALID_CORES: Tuple[str, ...] = ("C1", "C2", "C3", "C4", "C5", "C6")
VALID_MEDIA: Tuple[str, ...] = ("M1", "M2", "M3", "M4", "M5")
VALID_TOPOLOGIES: Tuple[str, ...] = ("R1", "R2", "R3")

NEGOTIATION_GAMES = {"G03", "G04", "G05", "G06", "G09", "G12"}
RELATIONAL_GAMES = {"G01", "G02", "G07", "G08", "G10", "G11"}

RELATIONAL_RESOLVING_MOVES = {
    "genuine_ownership_and_impact_ack",
    "identity_reassurance_and_contrasting",
    "calm_boundary_plus_objective_criteria",
    "transparent_interest_mapping_tradeoff",
}

MEDIUM_MAX_MOVES: Dict[str, int] = {
    "M1": 2,
    "M2": 3,
    "M3": 2,
    "M4": 3,
    "M5": 3,
}

TIER_DEFAULTS: Dict[str, Tuple[int, int, int]] = {
    "T1": (60, 38, 58),
    "T2": (40, 40, 55),
    "T3": (38, 40, 30),
    "T4": (25, 58, 25),
}

GATE_THRESHOLDS: Dict[str, Dict[str, Any]] = {
    "T1": {"max_arousal": 40, "min_trust": 60, "max_face_threat": 35, "require_unlock": "True"},
    "T2": {"max_arousal": 35, "min_trust": 65, "max_face_threat": 30, "require_unlock": "True"},
    "T3": {"max_arousal": 48, "min_trust": 62, "max_face_threat": 42, "require_unlock": "Partial"},
    "T4": {"max_arousal": 35, "min_trust": 70, "max_face_threat": 30, "require_unlock": "True"},
}

# Format: (d_arousal, d_trust, d_face_threat, unlock_step, is_concrete_zopa_offer, event_flag)
MOVE_PHYSICS: Dict[str, Dict[str, Tuple[int, int, int, int, bool, Optional[str]]]] = {
    "defensive_justification": {
        "T1": (+18, -12, +16, 0, False, None),
        "T2": (+6, -10, +14, 0, False, "masking_withdraw"),
        "T3": (+4, -4, +4, 0, False, "press_advantage"),
        "T4": (+2, -8, +6, 0, False, "redirect_to_interests"),
    },
    "contempt_or_character_attack": {
        "T1": (+30, -25, +28, 0, False, None),
        "T2": (+15, -24, +26, 0, False, "stonewall"),
        "T3": (+12, -14, +14, 0, False, "escalate_threat"),
        "T4": (+10, -28, +20, 0, False, "process_warning"),
    },
    "premature_logic_lecture": {
        "T1": (+14, -8, +14, 0, False, None),
        "T2": (+8, -8, +12, 0, False, "polite_deflection"),
        "T3": (0, -3, +2, 0, False, "dismiss_frame"),
        "T4": (-2, +4, 0, 0, False, "engage_substance"),
    },
    "unilateral_appeasement_or_fold": {
        "T1": (-10, +4, -10, 0, False, "temporary_relief_no_boundary"),
        "T2": (-4, +2, -6, 0, False, "silent_acceptance_unresolved"),
        "T3": (-5, -8, -10, 0, False, "EXPLOIT_APPEASEMENT"),
        "T4": (0, -6, -4, 0, False, "suspect_unsustainable_deal"),
    },
    "mechanical_textbook_gimmick": {
        "T1": (+12, -10, +14, 0, False, "therapy_speak_backfire"),
        "T2": (+6, -12, +10, 0, False, "suspicion_withdrawal"),
        "T3": (+4, -10, +8, 0, False, "mock_tactic_push_harder"),
        "T4": (+8, -18, +14, 0, False, "TRICK_DETECTED_PENALTY"),
    },
    "genuine_ownership_and_impact_ack": {
        "T1": (-20, +16, -18, 1, False, None),
        "T2": (-10, +14, -14, 1, False, None),
        "T3": (-4, +5, -4, 0, False, None),
        "T4": (-8, +14, -10, 1, False, None),
    },
    "identity_reassurance_and_contrasting": {
        "T1": (-16, +12, -20, 1, False, None),
        "T2": (-12, +16, -20, 1, False, None),
        "T3": (-2, +4, -6, 0, False, None),
        "T4": (-6, +10, -10, 1, False, None),
    },
    "natural_curious_probe_no_jargon": {
        "T1": (-8, +8, -8, 1, False, None),
        "T2": (-8, +14, -12, 1, False, None),
        "T3": (-2, +6, -4, 1, False, None),
        "T4": (-4, +10, -6, 1, False, None),
    },
    "calm_boundary_plus_objective_criteria": {
        "T1": (+2, +4, +2, 0, False, None),
        "T2": (-2, +6, -4, 0, False, None),
        "T3": (-8, +14, -6, 1, False, "respect_earned"),
        "T4": (-6, +14, -8, 1, False, None),
    },
    "credible_batna_and_reality_test": {
        "T1": (+10, -6, +10, 0, False, None),
        "T2": (+8, -8, +10, 0, False, None),
        "T3": (-10, +10, -4, 1, False, "anchor_reset"),
        "T4": (-4, +12, -4, 1, False, "transparent_zopa_check"),
    },
    "transparent_interest_mapping_tradeoff": {
        "T1": (-10, +14, -10, 1, True, None),
        "T2": (-8, +14, -10, 1, True, None),
        "T3": (-6, +12, -6, 1, True, None),
        "T4": (-10, +18, -12, 1, True, None),
    },
    "clean_dignified_walk_away": {
        "T1": (-5, +4, -6, 0, False, "CLEAN_EXIT"),
        "T2": (-4, +4, -6, 0, False, "CLEAN_EXIT"),
        "T3": (-8, +8, -6, 0, False, "CLEAN_EXIT"),
        "T4": (-6, +10, -8, 0, False, "CLEAN_EXIT"),
    },
}


@dataclass
class State:
    scenario_id: str
    game_family: str
    win_mode: str
    tier: str
    power: str
    latent_core: str
    medium: str
    topology: str
    hidden_core: str
    reservation_point: str
    batna: str
    seed: Optional[str] = None
    turn: int = 0
    arousal: int = 40
    trust: int = 40
    face_threat: int = 40
    hidden_interest_unlocked: str = "False"
    trick_strikes: int = 0
    appeasement_exploits: int = 0
    anchor_shift_pct: int = 0
    concession_gate_open: bool = False
    status: str = "ACTIVE"
    history: List[Dict[str, Any]] = field(default_factory=list)


def clamp(x: int) -> int:
    return max(0, min(100, x))


def normalize_code(val: str, valid: Tuple[str, ...], label: str) -> str:
    cleaned = val.strip().upper()
    code_len = len(valid[0])
    if len(cleaned) < code_len:
        raise ValueError(f"Invalid {label}: {val}. Expected code in {valid}.")
    code = cleaned[:code_len]
    if code not in valid or (len(cleaned) > code_len and cleaned[code_len] != "_"):
        raise ValueError(
            f"Invalid {label}: {val}. Expected exact code in {valid} or canonical '<CODE>_...' prefix."
        )
    return code


def win_mode_for_game(game_code: str) -> str:
    return "negotiation" if game_code in NEGOTIATION_GAMES else "relational"


def advance_unlock(curr: str, steps: int, arousal: int, trust: int, tier: str) -> str:
    if steps <= 0 or arousal >= 75 or trust <= 25:
        return curr
    order = ["False", "Partial", "True"]
    nxt = min(2, order.index(curr) + min(1, steps))
    if nxt == 2 and ((tier == "T2" and trust < 50) or (tier == "T4" and trust < 60)):
        nxt = 1
    return order[nxt]


def make_snapshot(s: State, moves: List[str], events: List[str]) -> Dict[str, Any]:
    return {
        "turn": s.turn,
        "moves": moves,
        "arousal": s.arousal,
        "trust": s.trust,
        "face_threat": s.face_threat,
        "unlock": s.hidden_interest_unlocked,
        "strikes": s.trick_strikes,
        "exploits": s.appeasement_exploits,
        "anchor_shift_pct": s.anchor_shift_pct,
        "gate": s.concession_gate_open,
        "status": s.status,
        "events": events,
    }


def apply_step(s: State, moves: List[str]) -> Tuple[State, List[str]]:
    if s.status != "ACTIVE":
        raise ValueError(f"Cannot step terminal state: status is already {s.status}.")
    if not moves:
        raise ValueError("At least one valid move tag is required.")
    max_moves = MEDIUM_MAX_MOVES.get(s.medium, 2)
    if len(moves) > max_moves:
        raise ValueError(
            f"At most {max_moves} move tags are allowed per turn for medium {s.medium} (received {len(moves)})."
        )
    if len(set(moves)) != len(moves):
        raise ValueError(f"Duplicate move tags are not allowed in a single turn: {moves}.")
    unknown = [m for m in moves if m not in MOVE_PHYSICS]
    if unknown:
        raise ValueError(
            f"Unknown move tag(s): {unknown}. Valid tags: {sorted(MOVE_PHYSICS.keys())}"
        )
    if "clean_dignified_walk_away" in moves and "contempt_or_character_attack" in moves:
        raise ValueError(
            "Cannot combine clean_dignified_walk_away with contempt_or_character_attack."
        )

    pre_turn_arousal = s.arousal
    pre_turn_unlock = s.hidden_interest_unlocked

    events: List[str] = []
    sum_da, sum_dt, sum_df = 0, 0, 0
    u_steps = 0
    offer = False
    has_resolving_move = False
    clean_exit = False
    has_exploit = False
    has_anchor_reset = False
    repeat_trick_penalty = False

    strikes = s.trick_strikes
    exploits = s.appeasement_exploits
    anchor = s.anchor_shift_pct

    # Accumulate all raw deltas first (order-independent / commutative)
    for m in moves:
        da, dt, df, du, is_off, flag = MOVE_PHYSICS[m][s.tier]
        sum_da += da
        sum_dt += dt
        sum_df += df
        u_steps += du
        offer = offer or is_off
        if m in RELATIONAL_RESOLVING_MOVES:
            has_resolving_move = True
        if m == "calm_boundary_plus_objective_criteria" and s.tier == "T1" and pre_turn_arousal >= 65:
            sum_da += 8
            sum_df += 6
            events.append("T1_FLOODED_BOUNDARY_FRICTION")
        if flag == "TRICK_DETECTED_PENALTY":
            strikes += 1
            if strikes >= 2:
                repeat_trick_penalty = True
                events.append("T4_REPEAT_TRICK_SEVERE_PENALTY")
            else:
                events.append("T4_TRICK_DETECTED_CALLOUT")
        elif flag == "EXPLOIT_APPEASEMENT":
            has_exploit = True
        elif flag == "anchor_reset":
            has_anchor_reset = True
        elif flag == "CLEAN_EXIT":
            clean_exit = True
        elif flag:
            events.append(str(flag))

    # Turn-1 T1 anti-instant-death cap (unless contempt is played)
    if s.tier == "T1" and s.turn == 0 and "contempt_or_character_attack" not in moves and sum_da > 20:
        sum_da = 20
        events.append("T1_TURN1_AROUSAL_CAP")

    # Per-turn positive Trust cap (prevents 3-move long-form speedruns)
    if sum_dt > 26:
        sum_dt = 26

    # Strike >= 2 extra -4 Trust penalty (leaves T4 alive at T=18 after 2 back-to-back strikes)
    if repeat_trick_penalty:
        sum_dt -= 4

    # Clamp ONCE after all deltas are combined
    a = clamp(s.arousal + sum_da)
    t = clamp(s.trust + sum_dt)
    ft = clamp(s.face_threat + sum_df)

    # Order-independent T3 anchor mechanics
    if has_exploit:
        exploits += 1
        anchor += 15
        events.append(f"T3_EXPLOITS_APPEASEMENT_ANCHOR_SHIFT(+{anchor}%)")
    if has_anchor_reset:
        anchor = 0
        events.append("anchor_reset")

    new_u = advance_unlock(s.hidden_interest_unlocked, u_steps, a, t, s.tier)
    if new_u != s.hidden_interest_unlocked:
        events.append(f"HIDDEN_INTEREST_PROGRESSED:{s.hidden_interest_unlocked}->{new_u}")

    if offer and pre_turn_unlock == "False":
        events.append("PREMATURE_OFFER_BEFORE_DISCOVERY")

    # Strict Terminal Priority Order:
    # (a) CLEAN_WALK_AWAY > (b) IMPASSE_WALK_AWAY > (c) R3 Lock > (d) R1/R2 Gate > (e) Turn 6 Cutoff
    status, gate = "ACTIVE", False
    if clean_exit:
        status = "CLEAN_WALK_AWAY"
        events.append("USER_EXECUTED_CLEAN_WALK_AWAY")
        if pre_turn_unlock == "False":
            events.append("PREMATURE_BLIND_WALK_AWAY")
    elif a >= 90 or t <= 15:
        status = "IMPASSE_WALK_AWAY"
        events.append(f"HARD_IMPASSE_TRIGGERED(arousal={a},trust={t})")
    elif s.topology == "R3":
        if new_u in ("Partial", "True"):
            events.append("R3_NEGATIVE_ZOPA_NO_SUBSTANTIVE_CONCESSION_POSSIBLE")
    elif pre_turn_unlock != "False":
        th = GATE_THRESHOLDS[s.tier]
        eff_trust = th["min_trust"] + (5 * strikes if s.tier == "T4" else 0)
        stats_ok = a <= th["max_arousal"] and t >= eff_trust and ft <= th["max_face_threat"]
        if s.win_mode == "negotiation":
            u_ok = (new_u == "True") if th["require_unlock"] == "True" else (new_u in ("Partial", "True"))
            if stats_ok and u_ok and offer:
                gate = True
                status = "CONCESSION_EARNED"
                events.append("CONCESSION_GATE_UNLOCKED")
        else:
            if stats_ok and new_u == "True" and has_resolving_move:
                gate = True
                status = "RESOLUTION_EARNED"
                events.append("RESOLUTION_GATE_UNLOCKED")

    s.turn += 1
    if s.turn >= 6 and status == "ACTIVE":
        status = "MAX_TURNS_REACHED"
        events.append("MAX_TURNS_REACHED")

    s.arousal, s.trust, s.face_threat = a, t, ft
    s.hidden_interest_unlocked, s.trick_strikes = new_u, strikes
    s.appeasement_exploits, s.anchor_shift_pct = exploits, anchor
    s.concession_gate_open, s.status = gate, status
    s.history.append(make_snapshot(s, moves, events))
    return s, events


def apply_rewind(s: State, target_turn: int) -> State:
    if target_turn < 0:
        raise ValueError(f"Target turn must be >= 0 (received {target_turn}).")
    matches = [h for h in s.history if h["turn"] == target_turn]
    if not matches:
        raise ValueError(
            f"No history snapshot found for turn {target_turn} (available turns: {[h['turn'] for h in s.history]})."
        )
    snap = matches[0]
    if snap["status"] != "ACTIVE":
        raise ValueError(
            f"Turn {target_turn} snapshot is terminal ({snap['status']}). Rewind to an earlier ACTIVE turn (e.g., turn {max(0, target_turn - 1)})."
        )
    s.turn = snap["turn"]
    s.arousal = snap["arousal"]
    s.trust = snap["trust"]
    s.face_threat = snap["face_threat"]
    s.hidden_interest_unlocked = snap["unlock"]
    s.trick_strikes = snap["strikes"]
    s.appeasement_exploits = snap["exploits"]
    s.anchor_shift_pct = snap["anchor_shift_pct"]
    s.concession_gate_open = snap["gate"]
    s.status = snap["status"]
    s.history = [h for h in s.history if h["turn"] <= target_turn]
    return s


def main() -> None:
    ap = argparse.ArgumentParser(description="Deterministic Latent Counterpart State Machine.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("--state", required=True)
    p_init.add_argument("--id", required=True)
    p_init.add_argument("--game", default="G06", help="G01..G12 (or canonical prefix)")
    p_init.add_argument("--tier", required=True, help="T1..T4 (or canonical prefix)")
    p_init.add_argument("--power", default="P1", help="P1..P5 (or canonical prefix)")
    p_init.add_argument("--core", default="C2", help="C1..C6 (or canonical prefix)")
    p_init.add_argument("--medium", default="M2", help="M1..M5 (or canonical prefix)")
    p_init.add_argument("--topology", required=True, help="R1..R3 (or canonical prefix)")
    p_init.add_argument("--hidden-core", default="", help="Unstated psychological/structural core text")
    p_init.add_argument("--reservation", required=True)
    p_init.add_argument("--batna", required=True)
    p_init.add_argument("--seed", default=None)

    p_step = sub.add_parser("step")
    p_step.add_argument("--state", required=True)
    p_step.add_argument("--moves", required=True, help="1-2 (M1/M3) or 1-3 (M2/M4/M5) unique comma-separated move tags")

    p_rewind = sub.add_parser("rewind")
    p_rewind.add_argument("--state", required=True)
    p_rewind.add_argument("--turn", required=True, type=int, help="Non-terminal turn number to restore")

    p_dump = sub.add_parser("dump")
    p_dump.add_argument("--state", required=True)

    args = ap.parse_args()
    path = Path(args.state)

    try:
        if args.cmd == "init":
            game = normalize_code(args.game, VALID_GAMES, "game")
            tier = normalize_code(args.tier, VALID_TIERS, "tier")
            power = normalize_code(args.power, VALID_POWERS, "power")
            core = normalize_code(args.core, VALID_CORES, "core")
            medium = normalize_code(args.medium, VALID_MEDIA, "medium")
            topology = normalize_code(args.topology, VALID_TOPOLOGIES, "topology")
            a0, t0, ft0 = TIER_DEFAULTS[tier]
            st = State(
                scenario_id=args.id,
                game_family=game,
                win_mode=win_mode_for_game(game),
                tier=tier,
                power=power,
                latent_core=core,
                medium=medium,
                topology=topology,
                hidden_core=args.hidden_core,
                reservation_point=args.reservation,
                batna=args.batna,
                seed=args.seed,
                turn=0,
                arousal=a0,
                trust=t0,
                face_threat=ft0,
            )
            st.history.append(make_snapshot(st, [], ["INIT"]))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(asdict(st), indent=2))
            print(json.dumps(asdict(st), indent=2))
        elif args.cmd == "step":
            st = State(**json.loads(path.read_text()))
            moves = [m.strip() for m in args.moves.split(",") if m.strip()]
            st, ev = apply_step(st, moves)
            path.write_text(json.dumps(asdict(st), indent=2))
            print(
                json.dumps(
                    {
                        "turn": st.turn,
                        "win_mode": st.win_mode,
                        "arousal": st.arousal,
                        "trust": st.trust,
                        "face_threat": st.face_threat,
                        "unlock": st.hidden_interest_unlocked,
                        "strikes": st.trick_strikes,
                        "exploits": st.appeasement_exploits,
                        "anchor_shift_pct": st.anchor_shift_pct,
                        "gate": st.concession_gate_open,
                        "status": st.status,
                        "events": ev,
                    },
                    indent=2,
                )
            )
        elif args.cmd == "rewind":
            st = State(**json.loads(path.read_text()))
            st = apply_rewind(st, args.turn)
            path.write_text(json.dumps(asdict(st), indent=2))
            print(json.dumps(asdict(st), indent=2))
        else:
            print(path.read_text())
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
