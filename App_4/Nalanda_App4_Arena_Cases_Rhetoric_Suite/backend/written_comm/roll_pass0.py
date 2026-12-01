#!/usr/bin/env python3
"""Stateless OS-entropy 6-Axis Pass 0 roller for Practicing Written Communication."""
import argparse
import json
import secrets
import sys
from typing import Any, Dict, List, Optional, Tuple

AXES: Dict[str, List[str]] = {
    "game_family": [
        "G01_Interpersonal_Domestic_Friction",
        "G02_Boundary_Enforcement_Saying_No",
        "G03_Accountability_Difficult_Feedback",
        "G04_Upward_Pushback_Authority_Alignment",
        "G05_Distributive_Bargaining",
        "G06_Integrative_Multi_Issue_Negotiation",
        "G07_Trust_Repair_Post_Failure",
        "G08_Acute_Deescalation_Stabilization",
        "G09_Horizontal_Persuasion_Coalition",
        "G10_Expository_Clarification_Framing",
        "G11_Cross_Cultural_High_Context_Bridging",
        "G12_Scope_Renegotiation_Covenant_Reset",
    ],
    "tier": [
        "T1_Reactive_Emotional_Layman",
        "T2_Indirect_Passive_Aggressive_Avoidant",
        "T3_Hardball_Distributive_Tactician",
        "T4_Trained_Integrative_Principled_Expert",
    ],
    "power": [
        "P1_Peer_Symmetric",
        "P2_Higher_Power_Counterpart",
        "P3_Lower_Power_Counterpart",
        "P4_High_Trust_Ongoing_At_Risk",
        "P5_One_Shot_Low_Trust_Adversarial",
    ],
    "latent_core": [
        "C1_Unstated_Identity_Threat",
        "C2_Hidden_Practical_Constraint",
        "C3_Misaligned_Incentives_Asymmetric_BATNA",
        "C4_Sunk_Cost_Face_Saving_Trap",
        "C5_Accumulated_Unspoken_Grievance",
        "C6_Third_Party_Audience_Forwardability",
    ],
    "medium": [
        "M1_Rapid_Text_Chat_Barrage",
        "M2_Formal_Email_Thread",
        "M3_Semi_Public_Group_Channel",
        "M4_Structured_Written_Proposal_Counteroffer",
        "M5_Formal_Escalation_Complaint_Notice",
    ],
    "topology": [
        "R1_Integrative_WinWin_ZOPA",
        "R2_Tight_Distributive_Boundary",
        "R3_No_Deal_Walk_Away_Optimal",
    ],
}

NEGOTIATION_GAMES = {"G03", "G04", "G05", "G06", "G09", "G12"}


def is_coherent(g: str, t: str, p: str, c: str, m: str, r: str) -> bool:
    """Enforce the 16 principled pairwise incompatibility bans (B01-B16)."""
    # B01: G04 x {P1, P3, P5}
    if g == "G04_Upward_Pushback_Authority_Alignment" and p in {
        "P1_Peer_Symmetric",
        "P3_Lower_Power_Counterpart",
        "P5_One_Shot_Low_Trust_Adversarial",
    }:
        return False
    # B02: G09 x P3
    if g == "G09_Horizontal_Persuasion_Coalition" and p == "P3_Lower_Power_Counterpart":
        return False
    # B03: G01 x {P5, M4, M5}
    if g == "G01_Interpersonal_Domestic_Friction" and (
        p == "P5_One_Shot_Low_Trust_Adversarial"
        or m in {
            "M4_Structured_Written_Proposal_Counteroffer",
            "M5_Formal_Escalation_Complaint_Notice",
        }
    ):
        return False
    # B04: G05 x R1
    if g == "G05_Distributive_Bargaining" and r == "R1_Integrative_WinWin_ZOPA":
        return False
    # B05: P5 x C5
    if p == "P5_One_Shot_Low_Trust_Adversarial" and c == "C5_Accumulated_Unspoken_Grievance":
        return False
    # B06: G07 x P5
    if g == "G07_Trust_Repair_Post_Failure" and p == "P5_One_Shot_Low_Trust_Adversarial":
        return False
    # B07: T4 x M1
    if t == "T4_Trained_Integrative_Principled_Expert" and m == "M1_Rapid_Text_Chat_Barrage":
        return False
    # B08: T1 x M4
    if t == "T1_Reactive_Emotional_Layman" and m == "M4_Structured_Written_Proposal_Counteroffer":
        return False
    # B09: T2 x G08
    if t == "T2_Indirect_Passive_Aggressive_Avoidant" and g == "G08_Acute_Deescalation_Stabilization":
        return False
    # B10: G08 x M4
    if g == "G08_Acute_Deescalation_Stabilization" and m == "M4_Structured_Written_Proposal_Counteroffer":
        return False
    # B11: T4 x G08
    if t == "T4_Trained_Integrative_Principled_Expert" and g == "G08_Acute_Deescalation_Stabilization":
        return False
    # B12: G12 x P5
    if g == "G12_Scope_Renegotiation_Covenant_Reset" and p == "P5_One_Shot_Low_Trust_Adversarial":
        return False
    # B13: G07 x R3
    if g == "G07_Trust_Repair_Post_Failure" and r == "R3_No_Deal_Walk_Away_Optimal":
        return False
    # B14: G08 x R3
    if g == "G08_Acute_Deescalation_Stabilization" and r == "R3_No_Deal_Walk_Away_Optimal":
        return False
    # B15: G10 x R3
    if g == "G10_Expository_Clarification_Framing" and r == "R3_No_Deal_Walk_Away_Optimal":
        return False
    # B16: G11 x T3
    if g == "G11_Cross_Cultural_High_Context_Bridging" and t == "T3_Hardball_Distributive_Tactician":
        return False
    return True


def resolve_prefix(axis: str, prefix: Optional[str]) -> Optional[str]:
    if not prefix:
        return None
    norm = prefix.strip().upper()
    if not norm:
        return None
    matches = [v for v in AXES[axis] if v.upper().startswith(norm)]
    if len(matches) != 1:
        raise ValueError(f"Invalid or ambiguous {axis} filter: {prefix}")
    return matches[0]


def topology_from_mod20(n: int) -> str:
    n %= 20
    if n <= 9:
        return "R1_Integrative_WinWin_ZOPA"
    if n <= 15:
        return "R2_Tight_Distributive_Boundary"
    return "R3_No_Deal_Walk_Away_Optimal"


def roll(
    game: Optional[str] = None,
    tier: Optional[str] = None,
    medium: Optional[str] = None,
    topology: Optional[str] = None,
    exclude_games: Optional[List[str]] = None,
    seed: Optional[str] = None,
) -> Dict[str, Any]:
    g_pin = resolve_prefix("game_family", game)
    t_pin = resolve_prefix("tier", tier)
    m_pin = resolve_prefix("medium", medium)
    r_pin = resolve_prefix("topology", topology)
    excl = {resolve_prefix("game_family", x) for x in (exclude_games or [])}
    seed_clean = seed.strip() if seed and seed.strip() else None

    for _ in range(100):
        mod20 = secrets.randbelow(20)
        t_sel = t_pin or AXES["tier"][secrets.randbelow(4)]
        r_sel = r_pin or topology_from_mod20(mod20)

        by_game: Dict[str, List[Tuple[str, str, str, str, str, str]]] = {}
        for g in AXES["game_family"]:
            if (g_pin and g != g_pin) or (not g_pin and g in excl):
                continue
            candidates = [
                (g, t_sel, p, c, m, r_sel)
                for p in AXES["power"]
                for c in AXES["latent_core"]
                for m in AXES["medium"]
                if (not m_pin or m == m_pin)
                if is_coherent(g, t_sel, p, c, m, r_sel)
            ]
            if candidates:
                by_game[g] = candidates

        if by_game:
            surviving_games = sorted(by_game.keys())
            g_chosen = surviving_games[secrets.randbelow(len(surviving_games))]
            game_pool = by_game[g_chosen]
            chosen = game_pool[secrets.randbelow(len(game_pool))]
            salt = secrets.token_hex(4)
            win_mode = "negotiation" if g_chosen[:3] in NEGOTIATION_GAMES else "relational"
            mandate = (
                "Anchor concrete persona and operational details to the user seed while preserving hidden tier, core, and topology."
                if seed_clean
                else "Apply Orthogonal Domain Sampling (unplayed sector dimension + concrete operational artifact) and Granular Persona Binding."
            )
            return {
                "entropy_salt": salt,
                "state_path_suggestion": f"/tmp/p3_state_{salt}.json",
                "mod20_roll": None if r_pin else mod20,
                "topology_pinned": bool(r_pin),
                "surviving_game_count": len(surviving_games),
                "candidate_pool_size": len(game_pool),
                "game_family": chosen[0],
                "win_mode": win_mode,
                "tier": chosen[1],
                "power": chosen[2],
                "latent_core": chosen[3],
                "medium": chosen[4],
                "topology": chosen[5],
                "seed": seed_clean,
                "anti_collapse_mandate": mandate,
            }

    raise ValueError(
        "No coherent 6-axis tuple satisfies the supplied filters (check bans B01-B16 or --exclude list)."
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Stateless OS-entropy 6-Axis Pass 0 roller.")
    ap.add_argument("--game", help="Prefix e.g. G04")
    ap.add_argument("--tier", help="Prefix e.g. T3")
    ap.add_argument("--medium", help="Prefix e.g. M2")
    ap.add_argument("--topology", help="Prefix e.g. R3")
    ap.add_argument("--exclude", nargs="*", default=[], help="Game prefixes already played")
    ap.add_argument("--seed", default=None, help="Optional domain micro-seed string")
    args = ap.parse_args()
    try:
        result = roll(
            game=args.game,
            tier=args.tier,
            medium=args.medium,
            topology=args.topology,
            exclude_games=args.exclude,
            seed=args.seed,
        )
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
