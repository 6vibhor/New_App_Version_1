"""Safe AST-to-SymPy quantitative claim evaluator (zero eval(), 2s timeout, DoS caps, game theory & econ)."""

from __future__ import annotations

import ast
import concurrent.futures
import math
import operator
import random
import re
from typing import Any

import sympy as sp

from backend.nemotron_control_plane.models import (
    QuantClaim,
    QuantClaimType,
    QuantEvalResult,
    QuantStatus,
    VerificationResult,
)

MAX_EXPONENT_ABS = 100.0
MAX_SYMBOLIC_BASE_EXPONENT = 20
MAX_EXP_ARG_ABS = 50.0
MAX_HYPERBOLIC_ARG_ABS = 50.0
MAX_FACTORIAL_ARG = 20
MAX_BINOMIAL_N = 30
MAX_POW_DEPTH = 2
MAX_EXPR_LEN = 500
MAX_AST_NODES = 160
MAX_AST_DEPTH = 30
# Retained for backward-compatibility of module attributes; verification runs in isolated per-call pools.
_MATH_VERIFY_POOL = concurrent.futures.ThreadPoolExecutor(max_workers=2, thread_name_prefix="sympy-verify")

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}
_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_SAFE_FUNCS: dict[str, Any] = {
    "sqrt": sp.sqrt,
    "cbrt": sp.cbrt,
    "log": sp.log,
    "ln": sp.log,
    "log10": lambda x: sp.log(x, 10),
    "log2": lambda x: sp.log(x, 2),
    "exp": sp.exp,
    "abs": sp.Abs,
    "Abs": sp.Abs,
    "min": sp.Min,
    "Min": sp.Min,
    "max": sp.Max,
    "Max": sp.Max,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "sec": sp.sec,
    "csc": sp.csc,
    "cot": sp.cot,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "arcsin": sp.asin,
    "arccos": sp.acos,
    "arctan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "asinh": sp.asinh,
    "acosh": sp.acosh,
    "atanh": sp.atanh,
    "factorial": sp.factorial,
    "binomial": sp.binomial,
}

_FUNC_POW_PAREN_RE = re.compile(
    r"\b(sin|cos|tan|sec|csc|cot|sinh|cosh|tanh|ln|log)\s*\^\s*(\{[^}]+\}|\d+)\s*\(([^()]+)\)"
)
_FUNC_POW_BARE_RE = re.compile(
    r"\b(sin|cos|tan|sec|csc|cot|sinh|cosh|tanh|ln|log)\s*\^\s*(\{[^}]+\}|\d+)\s+([a-zA-Z0-9_]+)"
)
_FUNC_BARE_ARG_RE = re.compile(r"\b(sin|cos|tan|sec|csc|cot|sinh|cosh|tanh|ln|log|sqrt)\s+([a-zA-Z0-9_]+)")
# Scientific notation (1e-5, 2.5E+3, 3e4) is never split into 1*e-5.
_IMPLICIT_MUL_NUM_VAR = re.compile(r"(\d)(?![eE][+-]?\d)\s*([a-zA-Z(])")
_IMPLICIT_MUL_PAREN = re.compile(r"(\))\s*([a-zA-Z0-9(])")
_IMPLICIT_MUL_VAR_PAREN = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
_UNION_SPLIT_RE = re.compile(r"\s*(?:\\cup|∪|\bU\b)\s*")
_EQUATION_PREFIX_RE = re.compile(r"^\s*[a-zA-Z\\][a-zA-Z0-9_{}\\]*(?:\([^)]*\))?\s*=\s*(.+)$")
_MATRIX_EQ_PREFIX_RE = re.compile(r"^\s*[A-Za-z_]\w*\s*=\s*(.+)$", re.DOTALL)
_LATEX_MATRIX_RE = re.compile(
    r"\\begin\{(?:p|b|v|V|B)?matrix\}(.+?)\\end\{(?:p|b|v|V|B)?matrix\}",
    re.DOTALL,
)
_CURRENCY_SCALED_RE = re.compile(r"(?:\\?\$|[€£¥₹])\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([kKmMbBtT])\b")
_CURRENCY_PLAIN_RE = re.compile(r"(?:\\?\$|[€£¥₹])\s*(?=\d)")
_STANDALONE_SCALED_RE = re.compile(r"^\s*([+-]?\d+(?:,\d{3})*(?:\.\d+)?)\s*([kKmMbBtT])\s*$")
_UPPER_SCALED_RE = re.compile(r"(?<![a-zA-Z_])(\d+(?:,\d{3})*(?:\.\d+)?)([KMBT])\b")
_THOUSANDS_COMMA_RE = re.compile(r"(?<=\d),(?=\d{3}(?:,\d{3})*(?!\d))")
_PCT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*\\?%(?!\s*[0-9a-zA-Z(\\$])")
_BPS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*bps?\b", re.IGNORECASE)

_SCALE_MAP = {
    "k": "1000",
    "K": "1000",
    "m": "1000000",
    "M": "1000000",
    "b": "1000000000",
    "B": "1000000000",
    "t": "1000000000000",
    "T": "1000000000000",
}

_GREEK_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("\\lambda", "lambda_"),
    ("\\alpha", "alpha"),
    ("\\beta", "beta"),
    ("\\gamma", "gamma"),
    ("\\theta", "theta"),
    ("\\sigma", "sigma"),
    ("\\mu", "mu"),
    ("\\pi", "pi"),
    ("λ", "lambda_"),
    ("α", "alpha"),
    ("β", "beta"),
    ("γ", "gamma"),
    ("θ", "theta"),
    ("σ", "sigma"),
    ("μ", "mu"),
    ("π", "pi"),
)

_LATEX_FUNC_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("\\arcsin", "asin"),
    ("\\arccos", "acos"),
    ("\\arctan", "atan"),
    ("\\asinh", "asinh"),
    ("\\acosh", "acosh"),
    ("\\atanh", "atanh"),
    ("\\sinh", "sinh"),
    ("\\cosh", "cosh"),
    ("\\tanh", "tanh"),
    ("\\sqrt", "sqrt"),
    ("\\sin", "sin"),
    ("\\cos", "cos"),
    ("\\tan", "tan"),
    ("\\sec", "sec"),
    ("\\csc", "csc"),
    ("\\cot", "cot"),
    ("\\ln", "ln"),
    ("\\log", "log"),
    ("\\exp", "exp"),
    ("\\left", ""),
    ("\\right", ""),
    ("\\quad", " "),
    ("\\,", ""),
    ("\\;", ""),
    ("\\!", ""),
    ("\\:", ""),
    ("\\ ", ""),
)

_INTEGRATION_CONSTANTS = frozenset({"C", "c", "k", "K", "c_1", "C_1"})


class UnsafeExpressionError(ValueError):
    """Raised when an expression violates the safe AST whitelist or DoS bounds."""


def _check_ast_limits(tree: ast.AST) -> None:
    """Enforce AST node-count and depth caps iteratively to prevent DoS."""
    node_count = 0
    max_depth = 0
    stack: list[tuple[ast.AST, int]] = [(tree, 0)]
    while stack:
        current, depth = stack.pop()
        node_count += 1
        if node_count > MAX_AST_NODES:
            raise UnsafeExpressionError(f"AST node count exceeds safety bound {MAX_AST_NODES}")
        if depth > max_depth:
            max_depth = depth
            if max_depth > MAX_AST_DEPTH:
                raise UnsafeExpressionError(f"AST depth exceeds safety bound {MAX_AST_DEPTH}")
        for child in ast.iter_child_nodes(current):
            stack.append((child, depth + 1))


def _eval_complex_number(expr: sp.Expr, label: str) -> complex:
    """Evaluate a numeric SymPy Expr to a finite Python complex without crashing on imaginary values."""
    try:
        c = complex(expr.evalf())
    except Exception as exc:
        raise UnsafeExpressionError(f"Unable to evaluate {label}: {exc}") from exc
    if not (math.isfinite(c.real) and math.isfinite(c.imag)):
        raise UnsafeExpressionError(f"Non-finite {label}: {c}")
    return c


def _eval_ast_node(node: ast.AST, env: dict[str, sp.Expr], pow_depth: int = 0, exp_depth: int = 0) -> sp.Expr:
    if isinstance(node, ast.Expression):
        return _eval_ast_node(node.body, env, pow_depth, exp_depth)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        val = float(node.value)
        if not math.isfinite(val):
            raise UnsafeExpressionError(f"Non-finite numeric constant: {val}")
        return sp.Float(val) if isinstance(node.value, float) else sp.Integer(node.value)
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        if node.id in ("pi", "e"):
            return sp.pi if node.id == "pi" else sp.E
        raise UnsafeExpressionError(f"Unknown variable: {node.id}")
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_ast_node(node.operand, env, pow_depth, exp_depth))
    if isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Pow):
            if pow_depth >= MAX_POW_DEPTH or exp_depth >= 1:
                raise UnsafeExpressionError("Nested exponentiation disallowed (anti-DoS)")
            left = _eval_ast_node(node.left, env, pow_depth + 1, exp_depth)
            right = _eval_ast_node(node.right, env, pow_depth + 1, exp_depth + 1)
            if right.is_number:
                c_exp = _eval_complex_number(right, "exponent")
                exp_mag = abs(c_exp)
                if exp_mag > MAX_EXPONENT_ABS:
                    raise UnsafeExpressionError(f"Exponent {c_exp} exceeds safety bound {MAX_EXPONENT_ABS}")
                if left.free_symbols and exp_mag > MAX_SYMBOLIC_BASE_EXPONENT:
                    raise UnsafeExpressionError(
                        f"Symbolic-base exponent {c_exp} exceeds safety bound {MAX_SYMBOLIC_BASE_EXPONENT}"
                    )
            return left**right
        if type(node.op) in _BIN_OPS:
            left = _eval_ast_node(node.left, env, pow_depth, exp_depth)
            right = _eval_ast_node(node.right, env, pow_depth, exp_depth)
            return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _SAFE_FUNCS:
        if node.keywords:
            raise UnsafeExpressionError("Keyword arguments disallowed in math expressions")
        args = [_eval_ast_node(a, env, pow_depth, exp_depth) for a in node.args]
        fn_name = node.func.id
        if fn_name == "exp" and len(args) == 1 and args[0].is_number:
            c_arg = _eval_complex_number(args[0], "exp argument")
            if abs(c_arg.real) > MAX_EXP_ARG_ABS:
                raise UnsafeExpressionError(f"exp({c_arg}) exceeds safety bound {MAX_EXP_ARG_ABS}")
        elif fn_name in ("sinh", "cosh") and len(args) == 1 and args[0].is_number:
            c_arg = _eval_complex_number(args[0], f"{fn_name} argument")
            if abs(c_arg.real) > MAX_HYPERBOLIC_ARG_ABS:
                raise UnsafeExpressionError(f"{fn_name}({c_arg}) exceeds safety bound {MAX_HYPERBOLIC_ARG_ABS}")
        elif fn_name == "factorial":
            if len(args) != 1:
                raise UnsafeExpressionError("factorial() requires exactly 1 argument")
            if args[0].is_number:
                c_arg = _eval_complex_number(args[0], "factorial argument")
                if (
                    abs(c_arg.imag) > 1e-12
                    or c_arg.real < 0
                    or c_arg.real > MAX_FACTORIAL_ARG
                    or abs(c_arg.real - round(c_arg.real)) > 1e-12
                ):
                    raise UnsafeExpressionError(
                        f"factorial({c_arg}) must be a real integer in [0, {MAX_FACTORIAL_ARG}]"
                    )
                args = [sp.Integer(int(round(c_arg.real)))]
        elif fn_name == "binomial":
            if len(args) != 2:
                raise UnsafeExpressionError("binomial() requires exactly 2 arguments")
            if args[0].is_number:
                c_n = _eval_complex_number(args[0], "binomial n")
                if abs(c_n.imag) > 1e-12 or c_n.real < 0 or c_n.real > MAX_BINOMIAL_N:
                    raise UnsafeExpressionError(f"binomial n={c_n} exceeds real safety bound [0, {MAX_BINOMIAL_N}]")
            if args[1].is_number:
                c_k = _eval_complex_number(args[1], "binomial k")
                if abs(c_k.imag) > 1e-12 or abs(c_k.real) > MAX_BINOMIAL_N:
                    raise UnsafeExpressionError(f"binomial k={c_k} exceeds real safety bound {MAX_BINOMIAL_N}")
        return _SAFE_FUNCS[fn_name](*args)
    raise UnsafeExpressionError(f"Disallowed AST node: {type(node).__name__}")


def safe_parse_expr(
    expr: str,
    variables: dict[str, float],
    free_symbols: set[str] | frozenset[str] = frozenset(),
) -> sp.Expr:
    """Parse math expression via ast.parse(mode='eval') and strict whitelist into a SymPy Expr."""
    if not expr or len(expr.strip()) > MAX_EXPR_LEN:
        raise UnsafeExpressionError("Expression empty or exceeds 500-char safety bound")
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except (SyntaxError, RecursionError) as exc:
        raise UnsafeExpressionError(f"Syntax error in expression: {exc}") from exc

    _check_ast_limits(tree)

    env: dict[str, sp.Expr] = {}
    for k, v in variables.items():
        if not math.isfinite(v):
            raise UnsafeExpressionError(f"Non-finite variable '{k}': {v}")
        env[k] = sp.Float(v)
    for sym_name in free_symbols:
        env[sym_name] = sp.Symbol(sym_name, real=True)
    return _eval_ast_node(tree, env, pow_depth=0)


def _validate_payoff_matrix(mat: list[list[tuple[float, float]]] | None) -> tuple[int, int]:
    if not mat or not mat[0]:
        raise ValueError("Empty payoff_matrix")
    cols = len(mat[0])
    for row in mat:
        if len(row) != cols:
            raise ValueError("Jagged payoff_matrix: all rows must have equal length")
        for cell in row:
            if len(cell) != 2 or not (math.isfinite(cell[0]) and math.isfinite(cell[1])):
                raise ValueError(f"Non-finite or invalid payoff tuple: {cell}")
    return len(mat), cols


def _verify_equation_or_inequality(claim: QuantClaim) -> VerificationResult:
    if not claim.lhs_expr or not claim.rhs_expr or not claim.comparator:
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.UNDECIDABLE,
            detail="Missing lhs_expr, rhs_expr, or comparator",
        )
    lhs = float(safe_parse_expr(claim.lhs_expr, claim.variables).evalf())
    rhs = float(safe_parse_expr(claim.rhs_expr, claim.variables).evalf())
    if not (math.isfinite(lhs) and math.isfinite(rhs)):
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.UNDECIDABLE,
            detail=f"Non-finite evaluation result: lhs={lhs}, rhs={rhs}",
        )
    delta = lhs - rhs
    tol = claim.tolerance
    if claim.comparator == "==":
        ok = abs(delta) <= tol
    elif claim.comparator == "<":
        ok = lhs < rhs - tol
    elif claim.comparator == "<=":
        ok = lhs <= rhs + tol
    elif claim.comparator == ">":
        ok = lhs > rhs + tol
    elif claim.comparator == ">=":
        ok = lhs >= rhs - tol
    else:
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Unknown comparator")

    return VerificationResult(
        claim_id=claim.claim_id,
        status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
        computed=round(lhs, 6),
        claimed=round(rhs, 6),
        delta=round(delta, 6),
        detail=f"Evaluated {claim.lhs_expr} ({lhs:.6f}) {claim.comparator} {claim.rhs_expr} ({rhs:.6f})",
    )


def _verify_npv_irr(claim: QuantClaim) -> VerificationResult:
    if not claim.cashflows or len(claim.cashflows) < 2:
        return VerificationResult(
            claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Requires >=2 cashflows"
        )
    cfs = claim.cashflows
    if all(abs(cf) <= 1e-12 for cf in cfs):
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.UNDECIDABLE,
            detail="All-zero cashflows: NPV/IRR is degenerate or undefined",
        )

    if claim.claimed_npv is not None and claim.discount_rate is not None:
        r = claim.discount_rate
        if r <= -1.0:
            return VerificationResult(
                claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="discount_rate must be > -1.0"
            )
        npv = sum(cf / ((1.0 + r) ** t) for t, cf in enumerate(cfs))
        delta = npv - claim.claimed_npv
        ok = abs(delta) <= claim.tolerance
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
            computed=round(npv, 6),
            claimed=round(claim.claimed_npv, 6),
            delta=round(delta, 6),
            detail=f"NPV(r={r}) = {npv:.6f} vs claimed {claim.claimed_npv:.6f}",
        )

    if claim.claimed_irr is not None:
        x = sp.Symbol("x", real=True)
        n = len(cfs) - 1
        rational_cfs = [sp.nsimplify(cf, rational=True, tolerance=1e-9) for cf in cfs]
        poly_expr = sum(cf_r * (x ** (n - t)) for t, cf_r in enumerate(rational_cfs))
        poly = sp.Poly(poly_expr, x)
        if poly.degree() < 1:
            return VerificationResult(
                claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Degenerate constant IRR polynomial"
            )
        claimed_irr = float(claim.claimed_irr)
        roots = [float(rt.evalf()) - 1.0 for rt in sp.real_roots(poly) if float(rt.evalf()) > 0.01]  # type: ignore[union-attr]
        valid_irrs = [r for r in roots if -0.99 < r < 10.0]
        if not valid_irrs:
            return VerificationResult(
                claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="No real IRR in (-0.99, 10.0)"
            )
        closest = min(valid_irrs, key=lambda r: abs(r - claimed_irr))
        delta = closest - claimed_irr
        ok = abs(delta) <= claim.tolerance
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
            computed=round(closest, 6),
            claimed=round(claimed_irr, 6),
            delta=round(delta, 6),
            detail=f"Real IRR(s)={[round(r, 6) for r in valid_irrs]} vs claimed {claimed_irr:.6f}",
        )

    return VerificationResult(
        claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Provide (discount_rate + claimed_npv) or claimed_irr"
    )


def _verify_elasticity(claim: QuantClaim) -> VerificationResult:
    if not claim.demand_expr or claim.price_point is None or claim.claimed_elasticity is None:
        return VerificationResult(
            claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Missing demand_expr, price_point, or claimed_elasticity"
        )
    p = sp.Symbol("p", real=True)
    q_expr = safe_parse_expr(claim.demand_expr, claim.variables, free_symbols={"p"})
    dq_dp = sp.diff(q_expr, p)
    q_val = float(q_expr.subs(p, claim.price_point).evalf())
    if not math.isfinite(q_val) or abs(q_val) < 1e-12:
        return VerificationResult(
            claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Demand Q(p)=0 or non-finite at price_point"
        )
    slope = float(dq_dp.subs(p, claim.price_point).evalf())
    elast = slope * (claim.price_point / q_val)
    delta = elast - claim.claimed_elasticity
    ok = abs(delta) <= claim.tolerance
    return VerificationResult(
        claim_id=claim.claim_id,
        status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
        computed=round(elast, 6),
        claimed=round(claim.claimed_elasticity, 6),
        delta=round(delta, 6),
        detail=f"Point elasticity at p={claim.price_point}: dQ/dp*(p/Q) = {elast:.6f}",
    )


def _verify_marginal_eq(claim: QuantClaim) -> VerificationResult:
    if not claim.tr_expr or not claim.tc_expr or claim.claimed_q_star is None:
        return VerificationResult(
            claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Missing tr_expr, tc_expr, or claimed_q_star"
        )
    q = sp.Symbol("q", real=True)
    tr = safe_parse_expr(claim.tr_expr, claim.variables, free_symbols={"q"})
    tc = safe_parse_expr(claim.tc_expr, claim.variables, free_symbols={"q"})
    mr = sp.diff(tr, q)
    mc = sp.diff(tc, q)
    sols: list[float] = []
    for s in sp.solve(sp.Eq(mr, mc), q):
        if s.is_real is False:
            continue
        try:
            c_val = complex(s.evalf())
            if abs(c_val.imag) <= 1e-9 and math.isfinite(c_val.real):
                sols.append(float(c_val.real))
        except Exception:
            continue
    if not sols:
        return VerificationResult(
            claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="No real solution to MR = MC"
        )
    # Second-order condition strictly required: d^2(Profit)/dq^2 < -1e-9 (rejects profit minima and inflection points!)
    profit_dd = sp.diff(mr - mc, q)
    valid_max: list[float] = []
    has_min = False
    for s in sols:
        dd_val = float(profit_dd.subs(q, s).evalf())
        if math.isfinite(dd_val):
            if dd_val < -1e-9:
                valid_max.append(s)
            elif dd_val > 1e-9:
                has_min = True
    if not valid_max:
        reason = (
            "MR=MC critical point(s) fail second-order maximum condition (d2Profit/dq2 > 0: profit minimum)"
            if has_min
            else "MR=MC critical point(s) fail second-order maximum condition (|d2Profit/dq2| <= 1e-9: inflection/flat point)"
        )
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.REFUTED,
            computed=None,
            claimed=round(claim.claimed_q_star, 6),
            detail=reason,
        )
    claimed_q = float(claim.claimed_q_star)
    closest = min(valid_max, key=lambda s: abs(s - claimed_q))
    delta = closest - claimed_q
    ok = abs(delta) <= claim.tolerance
    return VerificationResult(
        claim_id=claim.claim_id,
        status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
        computed=round(closest, 6),
        claimed=round(claimed_q, 6),
        delta=round(delta, 6),
        detail=f"MR=MC profit-maximizing q*={closest:.6f} vs claimed {claimed_q:.6f}",
    )


def _verify_nash_eq(claim: QuantClaim) -> VerificationResult:
    try:
        rows, cols = _validate_payoff_matrix(claim.payoff_matrix)
    except ValueError as exc:
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail=str(exc))
    mat = claim.payoff_matrix
    assert mat is not None

    if claim.claimed_strategy is not None:
        i_star, j_star = claim.claimed_strategy
        if not (0 <= i_star < rows and 0 <= j_star < cols):
            return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.REFUTED, detail="Strategy index out of bounds")
        u1_star = mat[i_star][j_star][0]
        u2_star = mat[i_star][j_star][1]
        best_u1 = max(mat[i][j_star][0] for i in range(rows))
        best_u2 = max(mat[i_star][j][1] for j in range(cols))
        ok = (u1_star + claim.tolerance >= best_u1) and (u2_star + claim.tolerance >= best_u2)
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
            computed={"best_u1_given_j": best_u1, "best_u2_given_i": best_u2, "u_at_claimed": (u1_star, u2_star)},
            claimed=claim.claimed_strategy,
            detail=f"Pure Nash check at {claim.claimed_strategy}: u=({u1_star},{u2_star}), best=({best_u1},{best_u2})",
        )

    if claim.claimed_mixed_p is not None and claim.claimed_mixed_q is not None and rows == 2 and cols == 2:
        p, q = sp.symbols("p q", real=True)
        u1_00, u2_00 = mat[0][0]
        u1_01, u2_01 = mat[0][1]
        u1_10, u2_10 = mat[1][0]
        u1_11, u2_11 = mat[1][1]
        expr_col = sp.simplify((p * u2_00 + (1 - p) * u2_10) - (p * u2_01 + (1 - p) * u2_11))
        expr_row = sp.simplify((q * u1_00 + (1 - q) * u1_01) - (q * u1_10 + (1 - q) * u1_11))
        if expr_col == 0 or expr_row == 0:
            return VerificationResult(
                claim_id=claim.claim_id,
                status=QuantStatus.UNDECIDABLE,
                detail="Degenerate 2x2 game: continuum of mixed strategies (indifference identically 0)",
            )
        sol = sp.linsolve([expr_col, expr_row], (p, q))
        if not sol:
            return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.REFUTED, detail="No unique 2x2 mixed Nash")
        sol_list = list(sol)  # type: ignore[arg-type]
        sol_tuple: tuple[Any, ...] = tuple(sol_list[0])  # type: ignore[arg-type]
        if any(not v.is_number for v in sol_tuple):
            return VerificationResult(
                claim_id=claim.claim_id,
                status=QuantStatus.UNDECIDABLE,
                detail="Non-unique parametric mixed Nash solution",
            )
        p_star, q_star = float(sol_tuple[0].evalf()), float(sol_tuple[1].evalf())
        if not (0.0 <= p_star <= 1.0 and 0.0 <= q_star <= 1.0):
            return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.REFUTED, detail="Mixed equilibrium outside [0,1]")
        dp = abs(p_star - claim.claimed_mixed_p)
        dq = abs(q_star - claim.claimed_mixed_q)
        ok = dp <= claim.tolerance and dq <= claim.tolerance
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.VERIFIED if ok else QuantStatus.REFUTED,
            computed={"p": round(p_star, 6), "q": round(q_star, 6)},
            claimed={"p": claim.claimed_mixed_p, "q": claim.claimed_mixed_q},
            delta=round(max(dp, dq), 6),
            detail=f"2x2 Mixed Nash (p*, q*) = ({p_star:.6f}, {q_star:.6f})",
        )

    return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Provide claimed_strategy or 2x2 mixed (p, q)")


def _verify_dominance(claim: QuantClaim) -> VerificationResult:
    try:
        rows, cols = _validate_payoff_matrix(claim.payoff_matrix)
    except ValueError as exc:
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail=str(exc))
    mat = claim.payoff_matrix
    assert mat is not None
    if claim.dominant_player is None or claim.dominant_action is None or claim.dominated_action is None:
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Missing dominance fields")
    a, b = claim.dominant_action, claim.dominated_action
    if a == b:
        return VerificationResult(
            claim_id=claim.claim_id,
            status=QuantStatus.REFUTED,
            computed=False,
            claimed=True,
            detail="An action cannot strictly dominate itself (dominant_action == dominated_action)",
        )
    if claim.dominant_player == 1:
        if not (0 <= a < rows and 0 <= b < rows):
            return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.REFUTED, detail="Row action out of bounds")
        strictly_dominates = all(mat[a][j][0] > mat[b][j][0] + claim.tolerance for j in range(cols))
    else:
        if not (0 <= a < cols and 0 <= b < cols):
            return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.REFUTED, detail="Col action out of bounds")
        strictly_dominates = all(mat[i][a][1] > mat[i][b][1] + claim.tolerance for i in range(rows))

    return VerificationResult(
        claim_id=claim.claim_id,
        status=QuantStatus.VERIFIED if strictly_dominates else QuantStatus.REFUTED,
        computed=strictly_dominates,
        claimed=True,
        detail=f"Player {claim.dominant_player} action {a} strictly dominates {b}: {strictly_dominates}",
    )


def verify_quant_claim(claim: QuantClaim) -> VerificationResult:
    """Dispatch structured quantitative claim to its deterministic SymPy/Python evaluator."""
    try:
        if not math.isfinite(claim.tolerance):
            return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Non-finite tolerance")
        if claim.claim_type in {QuantClaimType.EQUATION, QuantClaimType.INEQUALITY}:
            return _verify_equation_or_inequality(claim)
        if claim.claim_type == QuantClaimType.NPV_IRR:
            return _verify_npv_irr(claim)
        if claim.claim_type == QuantClaimType.ELASTICITY:
            return _verify_elasticity(claim)
        if claim.claim_type == QuantClaimType.MARGINAL_EQ:
            return _verify_marginal_eq(claim)
        if claim.claim_type == QuantClaimType.NASH_EQ:
            return _verify_nash_eq(claim)
        if claim.claim_type == QuantClaimType.DOMINANCE:
            return _verify_dominance(claim)
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail="Unsupported claim_type")
    except UnsafeExpressionError as exc:
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail=f"UNSAFE_EXPR: {exc}")
    except Exception as exc:
        return VerificationResult(claim_id=claim.claim_id, status=QuantStatus.UNDECIDABLE, detail=f"EVAL_ERROR: {exc}")


def _evaluate_claim_sync(claim: QuantClaim) -> dict[str, Any]:
    if not math.isfinite(claim.tolerance):
        raise UnsafeExpressionError("Non-finite tolerance")

    if claim.claim_type is not None:
        vr = verify_quant_claim(claim)
        if vr.status == QuantStatus.UNDECIDABLE:
            return {"claim_id": claim.claim_id, "status": "ERROR", "error": vr.detail, "computed": vr.computed, "claimed": vr.claimed}
        return {
            "claim_id": claim.claim_id,
            "computed": vr.computed,
            "claimed": vr.claimed,
            "relation": claim.comparator or claim.expected_relation,
            "status": vr.status.value,
            "detail": vr.detail,
        }

    expr_expr = safe_parse_expr(claim.expression, claim.variables)
    val = float(sp.N(expr_expr))
    if not math.isfinite(val):
        raise UnsafeExpressionError(f"Non-finite evaluation result: {val}")

    if claim.claimed_value is None:
        return {"claim_id": claim.claim_id, "computed": val, "status": "VERIFIED"}

    target = float(claim.claimed_value)
    if not math.isfinite(target):
        raise UnsafeExpressionError(f"Non-finite claimed_value: {target}")
    tol = max(claim.tolerance, abs(target) * 1e-3)
    rel = claim.expected_relation
    ok = False
    if rel == "==":
        ok = abs(val - target) <= tol
    elif rel == "!=":
        ok = abs(val - target) > tol
    elif rel == ">":
        ok = val > target
    elif rel == ">=":
        ok = val >= target - tol
    elif rel == "<":
        ok = val < target
    elif rel == "<=":
        ok = val <= target + tol

    return {
        "claim_id": claim.claim_id,
        "computed": round(val, 4),
        "claimed": target,
        "relation": rel,
        "status": "VERIFIED" if ok else "REFUTED",
    }


def _run_with_isolated_timeout(fn: Any, args: tuple[Any, ...], timeout_sec: float) -> Any:
    """Execute a callable in a fresh 1-worker executor so timeouts never wedge a global pool."""
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="sympy-iso")
    try:
        fut = pool.submit(fn, *args)
        return fut.result(timeout=timeout_sec)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def evaluate_quant_claims(claims: list[QuantClaim], timeout_sec: float = 2.0) -> QuantEvalResult:
    if not claims:
        return QuantEvalResult(ran=False, status="SKIPPED", computed_summary="")

    details: list[dict[str, Any]] = []
    refuted_msgs: list[str] = []
    verified_msgs: list[str] = []

    for c in claims[:5]:
        try:
            res = _run_with_isolated_timeout(_evaluate_claim_sync, (c,), timeout_sec)
            details.append(res)
            if res["status"] == "REFUTED":
                refuted_msgs.append(
                    res.get("detail")
                    or f"{c.claim_id}: computed={res['computed']} vs claimed {res['relation']} {res['claimed']}"
                )
            elif res["status"] == "VERIFIED":
                verified_msgs.append(f"{c.claim_id}: {res['computed']}")
        except concurrent.futures.TimeoutError:
            details.append({"claim_id": c.claim_id, "status": "ERROR", "error": f"Timed out after {timeout_sec}s"})
        except Exception as exc:
            details.append({"claim_id": c.claim_id, "status": "ERROR", "error": str(exc)})

    if refuted_msgs:
        return QuantEvalResult(
            ran=True,
            status="REFUTED",
            computed_summary="; ".join(refuted_msgs),
            details=details,
        )
    if any(d.get("status") == "VERIFIED" for d in details):
        return QuantEvalResult(
            ran=True,
            status="VERIFIED",
            computed_summary="; ".join(verified_msgs),
            details=details,
        )
    return QuantEvalResult(ran=True, status="ERROR", computed_summary="Unable to evaluate claim", details=details)


def _split_top_level_commas(text: str) -> list[str]:
    """Split a string on commas only at nesting depth 0 across (), [], {}."""
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    for ch in text:
        if ch in "([{":
            depth += 1
            buf.append(ch)
        elif ch in ")]}":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail or parts:
        parts.append(tail)
    return [p for p in parts if p]


def _extract_balanced(s: str, idx: int, open_ch: str, close_ch: str) -> tuple[str, int] | None:
    """Extract content inside balanced delimiters starting at or after whitespace from idx."""
    n = len(s)
    while idx < n and s[idx].isspace():
        idx += 1
    if idx >= n or s[idx] != open_ch:
        return None
    depth = 0
    start = idx + 1
    pos = idx
    while pos < n:
        ch = s[pos]
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return s[start:pos], pos + 1
        pos += 1
    return None


def _extract_brace_arg(s: str, idx: int) -> tuple[str, int] | None:
    """Extract a balanced {...} argument starting at idx."""
    return _extract_balanced(s, idx, "{", "}")


def _extract_tex_arg(s: str, idx: int) -> tuple[str, int] | None:
    """Extract either a balanced {...} argument or a single alphanumeric token (for braceless \\frac12)."""
    res = _extract_brace_arg(s, idx)
    if res is not None:
        return res
    n = len(s)
    while idx < n and s[idx].isspace():
        idx += 1
    if idx < n and s[idx].isalnum():
        return s[idx], idx + 1
    return None


def _rewrite_balanced_latex_commands(s: str) -> str:
    """Rewrite \\frac/\\dfrac/\\tfrac/\\cfrac, \\sqrt[n]{...}, \\binom, and \\log_{b} supporting nested braces."""
    for _ in range(8):
        out: list[str] = []
        i = 0
        n = len(s)
        changed = False
        while i < n:
            if s[i] == "\\":
                # \frac, \dfrac, \tfrac, \cfrac
                matched_frac = None
                for cmd in ("\\dfrac", "\\tfrac", "\\cfrac", "\\frac"):
                    if s.startswith(cmd, i) and (i + len(cmd) == n or not s[i + len(cmd)].isalpha()):
                        matched_frac = cmd
                        break
                if matched_frac is not None:
                    a1 = _extract_tex_arg(s, i + len(matched_frac))
                    if a1 is not None:
                        a2 = _extract_tex_arg(s, a1[1])
                        if a2 is not None:
                            out.append(f"(({a1[0]})/({a2[0]}))")
                            i = a2[1]
                            changed = True
                            continue

                # \sqrt[n]{x}
                if s.startswith("\\sqrt", i) and (i + 5 == n or not s[i + 5].isalpha()):
                    br = _extract_balanced(s, i + 5, "[", "]")
                    if br is not None:
                        arg = _extract_brace_arg(s, br[1])
                        if arg is not None:
                            out.append(f"(({arg[0]})**(1/({br[0]})))")
                            i = arg[1]
                            changed = True
                            continue

                # \binom, \dbinom, \tbinom
                matched_binom = None
                for cmd in ("\\dbinom", "\\tbinom", "\\binom"):
                    if s.startswith(cmd, i) and (i + len(cmd) == n or not s[i + len(cmd)].isalpha()):
                        matched_binom = cmd
                        break
                if matched_binom is not None:
                    b1 = _extract_brace_arg(s, i + len(matched_binom))
                    if b1 is not None:
                        b2 = _extract_brace_arg(s, b1[1])
                        if b2 is not None:
                            out.append(f"binomial({b1[0]}, {b2[0]})")
                            i = b2[1]
                            changed = True
                            continue

            # \log_ or log_ with balanced base & argument
            if s.startswith("\\log_", i) or (
                s.startswith("log_", i) and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_"))
            ):
                prefix_len = 5 if s.startswith("\\log_", i) else 4
                base_res = _extract_brace_arg(s, i + prefix_len)
                if base_res is None:
                    m_base = re.match(r"([0-9a-zA-Z]+)", s[i + prefix_len :])
                    if m_base:
                        base_res = (m_base.group(1), i + prefix_len + m_base.end())
                if base_res is not None:
                    base_str, next_idx = base_res
                    arg_res = _extract_balanced(s, next_idx, "(", ")") or _extract_brace_arg(s, next_idx)
                    if arg_res is None:
                        m_arg = re.match(r"\s+([0-9a-zA-Z]+)", s[next_idx:])
                        if m_arg:
                            arg_res = (m_arg.group(1), next_idx + m_arg.end())
                    if arg_res is not None:
                        out.append(f"log({arg_res[0]}, {base_str})")
                        i = arg_res[1]
                        changed = True
                        continue

            out.append(s[i])
            i += 1
        s = "".join(out)
        if not changed:
            break
    return s


def _rewrite_abs_bars(s: str) -> str:
    """Parse |...| (including nested |1 - |x|| and ||x| - 1|) using an operator-context stack."""
    s = s.replace("\\left|", "|").replace("\\right|", "|")
    if "|" not in s:
        return s
    open_after = {"", "(", "[", "{", ",", "+", "-", "*", "/", "^", "=", "<", ">"}
    out: list[str] = []
    bar_depth = 0
    last_non_ws = ""
    for ch in s:
        if ch == "|":
            if bar_depth == 0 or last_non_ws in open_after:
                out.append("Abs(")
                bar_depth += 1
                last_non_ws = "("
            else:
                out.append(")")
                bar_depth -= 1
                last_non_ws = ")"
        else:
            out.append(ch)
            if not ch.isspace():
                last_non_ws = ch
    if bar_depth != 0:
        return s
    return "".join(out)


def _apply_implicit_var_paren(s: str) -> str:
    """Convert x(x+1) -> x*(x+1) without breaking known function calls like sin(x)."""
    def _repl(match: re.Match[str]) -> str:
        name = match.group(1)
        if name in _SAFE_FUNCS:
            return match.group(0)
        return f"{name}*("

    return _IMPLICIT_MUL_VAR_PAREN.sub(_repl, s)


def _normalize_units_and_currency(
    s: str,
    *,
    strip_thousands: bool = True,
    blocked_suffixes: set[str] | frozenset[str] = frozenset(),
    allow_unprefixed_suffixes: bool = False,
) -> str:
    """Normalize currency, thousands separators, magnitude suffixes, percentages, and basis points."""
    blocked = set(blocked_suffixes)

    # Currency-prefixed scaled literals: $1.5M, $50k, $2.5B -> (1.5*1000000)
    def _curr_scaled(m: re.Match[str]) -> str:
        num = m.group(1).replace(",", "")
        mult = _SCALE_MAP[m.group(2)]
        return f"({num}*{mult})"

    s = _CURRENCY_SCALED_RE.sub(_curr_scaled, s)

    # Unprefixed magnitude suffixes only when explicitly enabled (numeric mode) and not a declared variable/symbol
    if allow_unprefixed_suffixes:
        m_standalone = _STANDALONE_SCALED_RE.match(s)
        if m_standalone and m_standalone.group(2) not in blocked:
            num = m_standalone.group(1).replace(",", "")
            mult = _SCALE_MAP[m_standalone.group(2)]
            return f"({num}*{mult})"

        def _upper_scaled(m: re.Match[str]) -> str:
            suffix = m.group(2)
            if suffix in blocked:
                return m.group(0)
            num = m.group(1).replace(",", "")
            mult = _SCALE_MAP[suffix]
            return f"({num}*{mult})"

        s = _UPPER_SCALED_RE.sub(_upper_scaled, s)

    # Strip remaining currency symbols directly before digits ($1,200 -> 1,200)
    s = _CURRENCY_PLAIN_RE.sub("", s)

    # Thousands separators (1,200 -> 1200)
    if strip_thousands:
        s = _THOUSANDS_COMMA_RE.sub("", s)

    # Basis points and percentages (negative lookahead preserves modulo e.g. 10 % 3)
    s = _BPS_RE.sub(r"(\1/10000)", s)
    s = _PCT_RE.sub(r"(\1/100)", s)
    return s


def _normalize_math_input(
    expr: str,
    *,
    preserve_braces: bool = False,
    strip_thousands: bool = True,
    blocked_suffixes: set[str] | frozenset[str] = frozenset(),
    allow_unprefixed_suffixes: bool = False,
) -> str:
    s = (expr or "").strip()
    if s.startswith("$$") and s.endswith("$$") and len(s) >= 4:
        s = s[2:-2].strip()
    elif s.startswith("$") and s.endswith("$") and len(s) >= 2:
        s = s[1:-1].strip()

    s = s.replace("\\infty", "oo").replace("∞", "oo").replace("−", "-")
    s = s.replace("\\cdot", "*").replace("\\times", "*").replace("\\div", "/").replace("÷", "/")

    # Units, currency, percentages, basis points before structural LaTeX rewrites
    s = _normalize_units_and_currency(
        s,
        strip_thousands=strip_thousands,
        blocked_suffixes=blocked_suffixes,
        allow_unprefixed_suffixes=allow_unprefixed_suffixes,
    )

    # Balanced-brace LaTeX rewrites (\frac, \sqrt[n]{...}, \binom, \log_b)
    s = _rewrite_balanced_latex_commands(s)

    # Absolute value bars including nested |1 - |x|| and \left|...\right|
    s = _rewrite_abs_bars(s)

    # Greek symbols (mapping \lambda / λ and bare keyword lambda -> lambda_)
    for src, dst in _GREEK_REPLACEMENTS:
        s = s.replace(src, dst)
    s = re.sub(r"\blambda\b", "lambda_", s)

    # LaTeX function and spacing commands (longer names first)
    for latex_fn, py_fn in _LATEX_FUNC_REPLACEMENTS:
        s = s.replace(latex_fn, py_fn)

    # Function powers and bare function arguments (\sin^2(x), \sin^2 x, \sin x)
    s = _FUNC_POW_PAREN_RE.sub(r"(\1(\3)**(\2))", s)
    s = _FUNC_POW_BARE_RE.sub(r"(\1(\3)**(\2))", s)
    s = _FUNC_BARE_ARG_RE.sub(r"\1(\2)", s)

    if not preserve_braces:
        s = s.replace("{", "(").replace("}", ")")

    s = s.replace("^", "**")
    s = _IMPLICIT_MUL_NUM_VAR.sub(r"\1*\2", s)
    s = _IMPLICIT_MUL_PAREN.sub(r"\1*\2", s)
    s = _apply_implicit_var_paren(s)
    return s.strip()


def extract_numeric_tokens_normalized(text: str) -> set[float]:
    """Extract normalized float values from free text (currency, %, bps, K/M/B/T, scientific notation)."""
    if not text:
        return set()
    results: set[float] = set()
    work = text

    def _add(val: float) -> None:
        if math.isfinite(val):
            results.add(val)

    # Basis points
    for m in _BPS_RE.finditer(work):
        _add(float(m.group(1)) / 10000.0)
    work = _BPS_RE.sub(" ", work)

    # Percentages
    for m in _PCT_RE.finditer(work):
        _add(float(m.group(1)) / 100.0)
    work = _PCT_RE.sub(" ", work)

    # Currency-scaled ($1.5M, $50k)
    for m in _CURRENCY_SCALED_RE.finditer(work):
        num = float(m.group(1).replace(",", ""))
        _add(num * float(_SCALE_MAP[m.group(2)]))
    work = _CURRENCY_SCALED_RE.sub(" ", work)

    # Standalone or token-level scaled (50k, 2.5B, 1.5M)
    scaled_re = re.compile(r"(?<![a-zA-Z_])([+-]?\d+(?:,\d{3})*(?:\.\d+)?)([kKmMbBtT])\b")
    for m in scaled_re.finditer(work):
        num = float(m.group(1).replace(",", ""))
        _add(num * float(_SCALE_MAP[m.group(2)]))
    work = scaled_re.sub(" ", work)

    # Strip remaining currency prefixes and thousands commas
    work = _CURRENCY_PLAIN_RE.sub("", work)
    work = _THOUSANDS_COMMA_RE.sub("", work)

    # Remaining plain & scientific numbers
    num_re = re.compile(r"(?<![a-zA-Z0-9_])[+-]?(?:\d+\.\d+|\d+)(?:[eE][+-]?\d+)?(?![a-zA-Z0-9_])")
    for m in num_re.finditer(work):
        try:
            _add(float(m.group(0)))
        except ValueError:
            continue
    return results


def _strip_equation_prefix(student_raw: str, canonical_raw: str, *, matrix_mode: bool = False) -> str:
    """Strip leading 'x =' or 'f(x) =' (or 'A =' for matrices) when canonical_raw is not an equation."""
    s = (student_raw or "").strip()
    c = (canonical_raw or "").strip()
    c_has_eq = bool(re.search(r"(?<![<>!=])=(?!=)", c))
    if c_has_eq:
        return s
    pattern = _MATRIX_EQ_PREFIX_RE if matrix_mode else _EQUATION_PREFIX_RE
    m = pattern.match(s)
    if m and not re.search(r"(?<![<>!=])=(?!=)", m.group(1)):
        return m.group(1).strip()
    return s


def _parse_endpoint(
    ep: str,
    variables: dict[str, float],
    syms: set[str],
    blocked_suffixes: set[str] | frozenset[str] = frozenset(),
) -> sp.Expr:
    cleaned = _normalize_math_input(ep, strip_thousands=True, blocked_suffixes=blocked_suffixes).replace("+oo", "oo")
    if cleaned in ("oo", "inf", "infinity"):
        return sp.oo
    if cleaned in ("-oo", "-inf", "-infinity"):
        return -sp.oo
    expr = safe_parse_expr(cleaned, variables, syms)
    if expr.is_number and not expr.free_symbols:
        try:
            return sp.nsimplify(expr, rational=True, tolerance=1e-9)
        except Exception:
            return expr
    return expr


def _parse_interval_union(
    raw_expr: str,
    variables: dict[str, float],
    syms: set[str],
    blocked_suffixes: set[str] | frozenset[str] = frozenset(),
) -> tuple[sp.Set, list[tuple[bool, bool, sp.Expr, sp.Expr]]]:
    """Parse an interval or union of intervals into a canonical SymPy Set and raw endpoint tuples."""
    cleaned = (raw_expr or "").strip()
    if cleaned.startswith("$$") and cleaned.endswith("$$") and len(cleaned) >= 4:
        cleaned = cleaned[2:-2].strip()
    elif cleaned.startswith("$") and cleaned.endswith("$") and len(cleaned) >= 2:
        cleaned = cleaned[1:-1].strip()
    cleaned = cleaned.replace("\\left", "").replace("\\right", "")

    raw_parts = [p.strip() for p in _UNION_SPLIT_RE.split(cleaned) if p.strip()]
    if not raw_parts:
        raise ValueError("Empty interval expression.")

    intervals: list[sp.Interval] = []
    parsed_specs: list[tuple[bool, bool, sp.Expr, sp.Expr]] = []
    for part in raw_parts:
        if len(part) < 5 or part[0] not in "([" or part[-1] not in ")]":
            raise ValueError(f"Invalid interval format: '{part}'; expected e.g. [a, b] or (-oo, 3).")
        left_open = part[0] == "("
        right_open = part[-1] == ")"
        ends = _split_top_level_commas(part[1:-1])
        if len(ends) != 2:
            raise ValueError(f"Interval '{part}' must have exactly two endpoints.")
        lo = _parse_endpoint(ends[0], variables, syms, blocked_suffixes=blocked_suffixes)
        hi = _parse_endpoint(ends[1], variables, syms, blocked_suffixes=blocked_suffixes)
        intervals.append(sp.Interval(lo, hi, left_open=left_open, right_open=right_open))
        parsed_specs.append((left_open, right_open, lo, hi))

    union_set: sp.Set = intervals[0] if len(intervals) == 1 else sp.Union(*intervals)
    return union_set, parsed_specs


def _extract_interval_components(sym_set: sp.Set) -> list[sp.Interval]:
    if isinstance(sym_set, sp.Interval):
        return [sym_set]
    if isinstance(sym_set, sp.Union):
        comps: list[sp.Interval] = []
        for arg in sym_set.args:
            if isinstance(arg, sp.Interval):
                comps.append(arg)
            else:
                return []
        return comps
    return []


def _is_zero_symbolic(
    diff: sp.Expr,
    syms: set[str],
    tolerance: float,
    scale_expr: sp.Expr | None = None,
) -> tuple[bool, str]:
    """Check if diff is identically zero using simplify, trigsimp, expand_log, and multi-regime numeric sampling."""
    try:
        d = sp.simplify(diff)
    except Exception:
        d = diff
    if d == 0 or d.equals(0):
        return True, "Symbolic expressions are algebraically equivalent."

    try:
        d_trig = sp.trigsimp(diff)
        if d_trig == 0:
            return True, "Symbolic expressions are trigonometrically equivalent."
    except Exception:
        pass

    try:
        d_log = sp.simplify(sp.expand_log(diff, force=True))
        if d_log == 0:
            return True, "Symbolic expressions are logarithmically equivalent."
    except Exception:
        pass

    if d.is_number and not d.free_symbols:
        try:
            num_diff = complex(d.evalf())
            if math.isfinite(num_diff.real) and math.isfinite(num_diff.imag):
                eff_tol = tolerance
                if scale_expr is not None and scale_expr.is_number:
                    try:
                        c_mag = abs(complex(scale_expr.evalf()))
                        if c_mag > 1.0:
                            eff_tol = max(tolerance, c_mag * 1e-4)
                    except Exception:
                        pass
                if abs(num_diff) <= eff_tol:
                    return True, f"Numeric value matches within tolerance ({abs(num_diff):.2e})."
        except Exception:
            pass
        return False, f"Symbolic mismatch: simplified difference is {d}."

    # Multi-regime deterministic sampling spanning negative, small, and larger positive values
    free_list = sorted(diff.free_symbols, key=lambda s: s.name)
    if free_list:
        base_grid = (-7.3, -1.7, -0.37, 0.23, 0.89, 2.41, 6.13, 12.7)
        has_sign_sensitive = bool(diff.atoms(sp.Abs, sp.Min, sp.Max))
        rng = random.Random(42)
        valid_checks = 0
        neg_checks = 0
        pos_checks = 0
        for base_val in base_grid:
            for attempt in range(3):
                subs_map: dict[sp.Symbol, sp.Float] = {}
                for v_idx, sym in enumerate(free_list):
                    jitter = rng.uniform(-0.11, 0.11) if (attempt > 0 or v_idx > 0) else 0.0
                    candidate = base_val + jitter
                    if base_val < 0 and candidate >= -0.05:
                        candidate = base_val - abs(jitter) - 0.05
                    elif base_val > 0 and candidate <= 0.05:
                        candidate = base_val + abs(jitter) + 0.05
                    subs_map[sym] = sp.Float(candidate)
                try:
                    val = complex(diff.subs(subs_map).evalf())
                except Exception:
                    continue
                if not (math.isfinite(val.real) and math.isfinite(val.imag)):
                    continue
                eff_tol = max(tolerance, 1e-6)
                if scale_expr is not None:
                    try:
                        c_val = complex(scale_expr.subs(subs_map).evalf())
                        if math.isfinite(c_val.real) and math.isfinite(c_val.imag) and abs(c_val) > 1.0:
                            eff_tol = max(eff_tol, abs(c_val) * 1e-4)
                    except Exception:
                        pass
                if abs(val) > eff_tol:
                    return False, f"Symbolic mismatch: simplified difference is {d}."
                valid_checks += 1
                if base_val < 0:
                    neg_checks += 1
                else:
                    pos_checks += 1
                break
        if valid_checks >= 5 and (not has_sign_sensitive or (neg_checks >= 1 and pos_checks >= 1)):
            return True, f"Symbolic expressions match across {valid_checks} sampled test points."

    return False, f"Symbolic mismatch: simplified difference is {d}."


def _exprs_equivalent(s_expr: sp.Expr, c_expr: sp.Expr, syms: set[str], tolerance: float) -> bool:
    if s_expr.is_infinite or c_expr.is_infinite:
        return bool(s_expr == c_expr)
    ok, _ = _is_zero_symbolic(s_expr - c_expr, syms, tolerance, scale_expr=c_expr)
    return ok


def _looks_like_matrix(raw_expr: str) -> bool:
    s = (raw_expr or "").strip()
    if s.startswith("$$") and s.endswith("$$") and len(s) >= 4:
        s = s[2:-2].strip()
    elif s.startswith("$") and s.endswith("$") and len(s) >= 2:
        s = s[1:-1].strip()
    if _LATEX_MATRIX_RE.search(s):
        return True
    if re.match(r"^\[\s*\[", s) and s.endswith("]"):
        return True
    return False


def _parse_matrix(
    raw_expr: str,
    variables: dict[str, float],
    syms: set[str],
    blocked_suffixes: set[str] | frozenset[str] = frozenset(),
) -> list[list[sp.Expr]]:
    """Parse LaTeX pmatrix/bmatrix or nested list [[1,2],[3,4]] / [1,2] into a 2D list of SymPy Exprs."""
    s = (raw_expr or "").strip()
    if s.startswith("$$") and s.endswith("$$") and len(s) >= 4:
        s = s[2:-2].strip()
    elif s.startswith("$") and s.endswith("$") and len(s) >= 2:
        s = s[1:-1].strip()

    m = _LATEX_MATRIX_RE.search(s)
    if m:
        body = m.group(1).strip()
        raw_rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
        if not raw_rows:
            raise ValueError("Empty LaTeX matrix.")
        matrix: list[list[sp.Expr]] = []
        for row in raw_rows:
            cells = [c.strip() for c in row.split("&")]
            parsed_row = [
                safe_parse_expr(_normalize_math_input(c, blocked_suffixes=blocked_suffixes), variables, syms)
                for c in cells
            ]
            matrix.append(parsed_row)
        cols = len(matrix[0])
        if cols == 0 or any(len(r) != cols for r in matrix):
            raise ValueError("Jagged LaTeX matrix.")
        return matrix

    # Nested bracket form [[1, 2], [3, 4]] or 1D vector [1, 2, 3]
    if not (s.startswith("[") and s.endswith("]")):
        raise ValueError("Matrix must be LaTeX matrix or bracketed list e.g. [[1, 2], [3, 4]].")
    inner = s[1:-1].strip()
    if not inner:
        raise ValueError("Empty matrix.")
    top_items = _split_top_level_commas(inner)
    if all(item.startswith("[") and item.endswith("]") for item in top_items):
        matrix = []
        for row_str in top_items:
            cells = _split_top_level_commas(row_str[1:-1])
            parsed_row = [
                safe_parse_expr(_normalize_math_input(c, blocked_suffixes=blocked_suffixes), variables, syms)
                for c in cells
            ]
            matrix.append(parsed_row)
        cols = len(matrix[0])
        if cols == 0 or any(len(r) != cols for r in matrix):
            raise ValueError("Jagged bracketed matrix.")
        return matrix

    # 1D vector treated as 1 x N matrix
    parsed_vec = [
        safe_parse_expr(_normalize_math_input(c, blocked_suffixes=blocked_suffixes), variables, syms)
        for c in top_items
    ]
    return [parsed_vec]


def _extract_candidate_symbols(
    expr: str,
    *,
    blocked_suffixes: set[str] | frozenset[str] = frozenset(),
    allow_unprefixed_suffixes: bool = False,
) -> set[str]:
    norm = _normalize_math_input(
        expr,
        strip_thousands=False,
        blocked_suffixes=blocked_suffixes,
        allow_unprefixed_suffixes=allow_unprefixed_suffixes,
    )
    if not norm or len(norm) > MAX_EXPR_LEN:
        return set()
    reserved = set(_SAFE_FUNCS.keys()) | {"pi", "e", "oo", "inf", "infinity", "U", "cup"}
    try:
        tree = ast.parse(norm, mode="eval")
        return {
            node.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Name) and node.id not in reserved
        }
    except SyntaxError:
        # Fallback for interval unions, sets, matrices, or LaTeX structures
        cleaned = _LATEX_MATRIX_RE.sub(lambda m: m.group(1), expr or "")
        cleaned = _normalize_math_input(
            cleaned,
            preserve_braces=True,
            strip_thousands=False,
            blocked_suffixes=blocked_suffixes,
            allow_unprefixed_suffixes=allow_unprefixed_suffixes,
        )
        cleaned = re.sub(r"\\cup|∪", " ", cleaned)
        tokens = re.findall(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\b", cleaned)
        return {t for t in tokens if t not in reserved}


def _verify_math_equivalence_sync(
    student_expr: str,
    canonical_expr: str,
    variables: dict[str, float],
    free_symbols: set[str],
    answer_type: str,
    tolerance: float,
) -> tuple[bool, str]:
    raw_student = (student_expr or "").strip()
    raw_canonical = (canonical_expr or "").strip()
    if not raw_student:
        return False, "Empty student expression."
    if not raw_canonical:
        return False, "Empty canonical expression."

    # Remap Python reserved keyword 'lambda' -> 'lambda_'
    vars_mapped = {("lambda_" if k == "lambda" else k): v for k, v in variables.items()}
    declared_free = {("lambda_" if s == "lambda" else s) for s in free_symbols}

    # Auto-detect matrix (checking after stripping optional matrix equation prefix too)
    eff_type = answer_type
    candidate_student_mat = _strip_equation_prefix(raw_student, raw_canonical, matrix_mode=True)
    if eff_type == "symbolic" and (
        _looks_like_matrix(raw_student)
        or _looks_like_matrix(candidate_student_mat)
        or _looks_like_matrix(raw_canonical)
    ):
        eff_type = "matrix"

    if eff_type == "matrix":
        raw_student = _strip_equation_prefix(raw_student, raw_canonical, matrix_mode=True)
    elif eff_type not in ("interval", "set"):
        raw_student = _strip_equation_prefix(raw_student, raw_canonical)

    blocked_suffixes = set(declared_free) | set(vars_mapped.keys())
    allow_unprefixed = eff_type == "numeric"

    is_set = eff_type == "set"
    s_norm = _normalize_math_input(
        raw_student,
        preserve_braces=is_set,
        strip_thousands=not is_set,
        blocked_suffixes=blocked_suffixes,
        allow_unprefixed_suffixes=allow_unprefixed,
    )
    c_norm = _normalize_math_input(
        raw_canonical,
        preserve_braces=is_set,
        strip_thousands=not is_set,
        blocked_suffixes=blocked_suffixes,
        allow_unprefixed_suffixes=allow_unprefixed,
    )
    if not s_norm:
        return False, "Empty student expression."
    if not c_norm:
        return False, "Empty canonical expression."

    if declared_free:
        syms = set(declared_free)
    else:
        syms = (
            _extract_candidate_symbols(
                raw_canonical, blocked_suffixes=blocked_suffixes, allow_unprefixed_suffixes=allow_unprefixed
            )
            | _extract_candidate_symbols(
                raw_student, blocked_suffixes=blocked_suffixes, allow_unprefixed_suffixes=allow_unprefixed
            )
        ) - set(vars_mapped.keys())

    if eff_type == "antiderivative":
        syms = syms | (_INTEGRATION_CONSTANTS - set(vars_mapped.keys()))

    if eff_type == "interval":
        try:
            s_union, _ = _parse_interval_union(raw_student, vars_mapped, syms, blocked_suffixes=blocked_suffixes)
            c_union, _ = _parse_interval_union(raw_canonical, vars_mapped, syms, blocked_suffixes=blocked_suffixes)
        except ValueError as exc:
            return False, str(exc)

        if s_union == c_union:
            return True, "Interval endpoints and brackets match."
        try:
            if s_union.symmetric_difference(c_union) == sp.EmptySet:
                return True, "Interval unions are mathematically equivalent."
        except Exception:
            pass

        # Fallback: component-by-component comparison with tolerance
        s_comps = _extract_interval_components(s_union)
        c_comps = _extract_interval_components(c_union)
        if not s_comps or len(s_comps) != len(c_comps):
            return False, f"Interval union mismatch: got {s_union}, expected {c_union}."

        def _sort_key(iv: sp.Interval) -> tuple[float, float]:
            lo_v = float(iv.start.evalf()) if iv.start.is_number else 0.0
            hi_v = float(iv.end.evalf()) if iv.end.is_number else 0.0
            return (lo_v, hi_v)

        try:
            s_sorted = sorted(s_comps, key=_sort_key)
            c_sorted = sorted(c_comps, key=_sort_key)
        except Exception:
            s_sorted, c_sorted = s_comps, c_comps

        for si, ci in zip(s_sorted, c_sorted):
            if si.left_open != ci.left_open or si.right_open != ci.right_open:
                return False, f"Interval bracket mismatch: got {si}, expected {ci}."
            if not _exprs_equivalent(si.start, ci.start, syms, tolerance):
                return False, f"Interval lower endpoint mismatch: {si.start} vs {ci.start}"
            if not _exprs_equivalent(si.end, ci.end, syms, tolerance):
                return False, f"Interval upper endpoint mismatch: {si.end} vs {ci.end}"
        return True, "Interval endpoints and brackets match within tolerance."

    if eff_type == "set":
        s_inner = s_norm[1:-1] if (s_norm.startswith("{") and s_norm.endswith("}")) else s_norm
        c_inner = c_norm[1:-1] if (c_norm.startswith("{") and c_norm.endswith("}")) else c_norm
        raw_s_items = [
            safe_parse_expr(_normalize_math_input(x, blocked_suffixes=blocked_suffixes), vars_mapped, syms)
            for x in _split_top_level_commas(s_inner)
        ]
        raw_c_items = [
            safe_parse_expr(_normalize_math_input(x, blocked_suffixes=blocked_suffixes), vars_mapped, syms)
            for x in _split_top_level_commas(c_inner)
        ]

        # Deduplicate mathematically equivalent elements in both sets
        def _dedup(items: list[sp.Expr]) -> list[sp.Expr]:
            unique: list[sp.Expr] = []
            for item in items:
                if not any(_exprs_equivalent(item, u, syms, tolerance) for u in unique):
                    unique.append(item)
            return unique

        s_items = _dedup(raw_s_items)
        c_items = _dedup(raw_c_items)
        if len(s_items) != len(c_items):
            return False, f"Set cardinality mismatch: got {len(s_items)} elements, expected {len(c_items)}."
        used = [False] * len(s_items)
        for ci in c_items:
            matched = False
            for idx, si in enumerate(s_items):
                if used[idx]:
                    continue
                if _exprs_equivalent(si, ci, syms, tolerance):
                    used[idx] = True
                    matched = True
                    break
            if not matched:
                return False, f"Set element {ci} not matched in student answer."
        return True, "Set elements match."

    if eff_type == "matrix":
        try:
            s_mat = _parse_matrix(raw_student, vars_mapped, syms, blocked_suffixes=blocked_suffixes)
            c_mat = _parse_matrix(raw_canonical, vars_mapped, syms, blocked_suffixes=blocked_suffixes)
        except ValueError as exc:
            return False, str(exc)
        if len(s_mat) != len(c_mat) or len(s_mat[0]) != len(c_mat[0]):
            return (
                False,
                f"Matrix shape mismatch: got {len(s_mat)}x{len(s_mat[0])}, expected {len(c_mat)}x{len(c_mat[0])}.",
            )
        for r_idx, (s_row, c_row) in enumerate(zip(s_mat, c_mat)):
            for c_idx, (s_cell, c_cell) in enumerate(zip(s_row, c_row)):
                if not _exprs_equivalent(s_cell, c_cell, syms, tolerance):
                    return False, f"Matrix entry ({r_idx}, {c_idx}) mismatch: {s_cell} vs {c_cell}."
        return True, f"Matrix ({len(c_mat)}x{len(c_mat[0])}) entries match."

    s_sym = safe_parse_expr(s_norm, vars_mapped, syms)
    c_sym = safe_parse_expr(c_norm, vars_mapped, syms)

    if eff_type == "antiderivative":
        if declared_free:
            diff_vars = [sp.Symbol(v, real=True) for v in sorted(declared_free)]
        elif c_sym.free_symbols:
            extra = {sym.name for sym in (s_sym.free_symbols - c_sym.free_symbols)}
            non_const_extra = extra - _INTEGRATION_CONSTANTS
            diff_vars = sorted(c_sym.free_symbols, key=lambda sym: sym.name)
            for name in sorted(non_const_extra):
                diff_vars.append(sp.Symbol(name, real=True))
        else:
            diff_vars = sorted(
                [sym for sym in s_sym.free_symbols if sym.name not in _INTEGRATION_CONSTANTS],
                key=lambda sym: sym.name,
            )

        if not diff_vars:
            return True, "Constant antiderivatives differ by a constant."

        delta_expr = s_sym - c_sym
        for v in diff_vars:
            deriv = sp.diff(delta_expr, v)
            ok, msg = _is_zero_symbolic(deriv, syms, tolerance)
            if not ok:
                return False, f"Antiderivative mismatch with respect to {v}: d/d{v}(diff) = {sp.simplify(deriv)}."
        return True, "Antiderivatives are equivalent up to an additive constant."

    if eff_type == "numeric":
        sv = float(s_sym.evalf())
        cv = float(c_sym.evalf())
        if not (math.isfinite(sv) and math.isfinite(cv)):
            return False, "Non-finite numeric evaluation."
        delta = abs(sv - cv)
        eff_tol = max(tolerance, abs(cv) * 1e-4) if abs(cv) > 1.0 else tolerance
        if delta <= eff_tol:
            return True, f"Numeric match within {eff_tol:.2e} (|{sv:.6g} - {cv:.6g}| = {delta:.2e})."
        return False, f"Numeric mismatch: computed {sv:.6g}, expected {cv:.6g} (delta={delta:.2e})."

    # Default: symbolic equivalence
    return _is_zero_symbolic(s_sym - c_sym, syms, tolerance, scale_expr=c_sym)


def verify_math_equivalence(
    student_expr: str,
    canonical_expr: str,
    *,
    variables: dict[str, float] | None = None,
    free_symbols: list[str] | set[str] | frozenset[str] | None = None,
    answer_type: str = "symbolic",
    tolerance: float = 1e-4,
    timeout_sec: float = 2.0,
) -> tuple[bool, str]:
    """Safely verify student vs canonical math expression via AST-to-SymPy with isolated timeout."""
    vars_dict = {("lambda_" if k == "lambda" else k): v for k, v in (variables or {}).items()}
    syms_set = {("lambda_" if s == "lambda" else s) for s in (free_symbols or ())}
    try:
        return _run_with_isolated_timeout(
            _verify_math_equivalence_sync,
            (student_expr, canonical_expr, vars_dict, syms_set, answer_type, tolerance),
            timeout_sec,
        )
    except concurrent.futures.TimeoutError:
        return False, f"Verification timed out after {timeout_sec}s."
    except UnsafeExpressionError as exc:
        return False, f"Unsafe or invalid expression: {exc}"
    except Exception as exc:
        return False, f"Verification error: {exc}"


# ---------------------------------------------------------------------------
# Upgraded Multi-Agent Symbolic/Numerical & 5-Vector Zero-Leak Verifier
# ---------------------------------------------------------------------------

from typing import Literal

RungType = Literal[
    "conceptual_anchor",
    "structural_setup",
    "intermediate_invariant",
    "near_terminal_check",
]

CANONICAL_RUNG_SEQUENCE: tuple[RungType, ...] = (
    "conceptual_anchor",
    "structural_setup",
    "intermediate_invariant",
    "near_terminal_check",
)

CANONICAL_RUNG_LABELS: dict[RungType, str] = {
    "conceptual_anchor": "Step 1 · Conceptual Anchor",
    "structural_setup": "Step 2 · Structural Setup",
    "intermediate_invariant": "Step 3 · Intermediate Invariant",
    "near_terminal_check": "Step 4 · Near-Terminal Check",
}

DEFAULT_RUNG_SLOT_MAP: dict[RungType, int] = {
    "conceptual_anchor": 1,
    "structural_setup": 3,
    "intermediate_invariant": 4,
    "near_terminal_check": 5,
}

_NUMERIC_LITERAL_Or_RATIO_RE = re.compile(
    r"(?<![A-Za-z0-9_])([+-]?\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?)(?![A-Za-z0-9_])"
)
_QV_MATH_SPAN_RE = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$|`([^`]+)`", re.DOTALL)
_QV_LATEX_FRAC_RE = re.compile(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
_QV_ANSWER_LEAD_RE_TMPL = (
    r"(?:final\s+answer|the\s+answer|result|evaluates\s+to|simplifies\s+to|equals|yields|gives)"
    r"\s*(?:is|=|:)?\s*[\$`]?\s*{pat}(?![A-Za-z0-9_])"
)


def _qv_normalize_expr_text(expr: str) -> str:
    s = (expr or "").strip()
    for _ in range(3):
        s_new = _QV_LATEX_FRAC_RE.sub(r"(\1)/(\2)", s)
        if s_new == s:
            break
        s = s_new
    s = s.replace("^", "**").replace("\\cdot", "*").replace("\\times", "*")
    s = re.sub(r"\\(left|right|quad|,|;|!)", "", s)
    s = re.sub(r"\s+", "", s).lower()
    return s


def _hint_leaks_answer(
    hint: str,
    canonical: str,
    *,
    variables: dict[str, float] | None = None,
    free_symbols: list[str] | None = None,
    answer_type: str = "symbolic",
) -> bool:
    """Return True if hint directly or equivalently exposes canonical_answer."""
    h = (hint or "").strip()
    c = (canonical or "").strip()
    vars_dict = variables or {}
    syms_list = list(free_symbols or [])
    if not h or not c:
        return False

    is_atomic_short = len(c) <= 2 and re.fullmatch(r"-?[A-Za-z0-9]+", c) is not None

    if is_atomic_short:
        if re.search(_QV_ANSWER_LEAD_RE_TMPL.format(pat=re.escape(c)), h, re.IGNORECASE):
            return True
    else:
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(c)}(?![A-Za-z0-9_])", h, re.IGNORECASE):
            return True

    norm_c = _qv_normalize_expr_text(c)
    norm_h = _qv_normalize_expr_text(h)
    norm_c_no_star = norm_c.replace("*", "")
    norm_h_no_star = norm_h.replace("*", "")
    if len(norm_c) >= 3 and (
        norm_c in norm_h or (len(norm_c_no_star) >= 3 and norm_c_no_star in norm_h_no_star)
    ):
        return True

    for match in _QV_MATH_SPAN_RE.finditer(h):
        span = next((g for g in match.groups() if g is not None), "").strip()
        if not span:
            continue
        if is_atomic_short and "=" not in span:
            continue
        candidates = [span.split("=")[-1].strip()] if "=" in span else [span]
        for cand in candidates:
            if not cand or len(cand) > 120:
                continue
            if is_atomic_short and re.fullmatch(r"[A-Za-z]\s*=\s*" + re.escape(c), span):
                continue
            cand_sympy = _QV_LATEX_FRAC_RE.sub(r"(\1)/(\2)", cand).replace("^", "**")
            try:
                ok, _ = verify_math_equivalence(
                    cand_sympy,
                    c,
                    variables=vars_dict,
                    free_symbols=syms_list,
                    answer_type=answer_type,
                )
            except Exception:
                ok = False
            if ok:
                return True

    return False


def verify_dual_symbolic_witness(
    canonical_answer: str,
    verification_witness_expr: str,
    *,
    variables: dict[str, float] | None = None,
    free_symbols: list[str] | set[str] | None = None,
    domain_assumptions: dict[str, list[str]] | None = None,
    answer_type: str = "symbolic",
    tolerance: float = 1e-5,
) -> tuple[bool, str]:
    """Verify that canonical_answer parses cleanly AND matches verification_witness_expr."""
    vars_dict = variables or {}
    syms_list = list(free_symbols or [])

    ok_self, detail_self = verify_math_equivalence(
        canonical_answer,
        canonical_answer,
        variables=vars_dict,
        free_symbols=syms_list,
        answer_type=answer_type,
        tolerance=tolerance,
    )
    if not ok_self:
        return False, f"canonical_answer failed SymPy parse/self-check: {detail_self}"

    witness = (verification_witness_expr or "").strip()
    if not witness:
        return True, "canonical_answer verified (no separate witness provided)."

    ok_cross, detail_cross = verify_math_equivalence(
        witness,
        canonical_answer,
        variables=vars_dict,
        free_symbols=syms_list,
        answer_type=answer_type,
        tolerance=tolerance,
    )
    if not ok_cross:
        return (
            False,
            f"Dual-witness mismatch between canonical_answer ({canonical_answer!r}) "
            f"and verification_witness_expr ({witness!r}): {detail_cross}",
        )

    dom = domain_assumptions or {}
    pos_syms = set(dom.get("positive_symbols") or [])
    prob_syms = set(dom.get("probability_symbols") or [])
    if (pos_syms or prob_syms) and answer_type in ("symbolic", "numeric"):
        try:
            c_norm = _normalize_math_input(canonical_answer, blocked_suffixes=set(syms_list) | set(vars_dict.keys()))
            w_norm = _normalize_math_input(witness, blocked_suffixes=set(syms_list) | set(vars_dict.keys()))
            c_expr = safe_parse_expr(c_norm, vars_dict, set(syms_list))
            w_expr = safe_parse_expr(w_norm, vars_dict, set(syms_list))
            for idx, test_pt in enumerate((0.15, 0.35, 0.65, 0.85)):
                subs_map: dict[sp.Symbol, sp.Float] = {}
                for s_name in syms_list:
                    sym_obj = sp.Symbol("lambda_" if s_name == "lambda" else s_name, real=True)
                    if s_name in prob_syms:
                        subs_map[sym_obj] = sp.Float(test_pt)
                    elif s_name in pos_syms:
                        subs_map[sym_obj] = sp.Float(test_pt * 4.0 + 0.5 * (idx + 1))
                    else:
                        subs_map[sym_obj] = sp.Float(test_pt * 2.0 - 0.8)
                diff_val = abs(complex((c_expr - w_expr).subs(subs_map).evalf()))
                if not math.isfinite(diff_val) or diff_val > max(tolerance, 1e-4):
                    return False, f"Domain-constrained grid mismatch at point {idx + 1}: delta={diff_val:.2e}"
        except Exception as exc:
            return False, f"Domain-constrained evaluation error: {exc}"

    return True, "Dual symbolic witness and domain-constrained grid verified."


def _extract_prompt_numeric_givens(prompt_md: str) -> set[float]:
    """Extract numeric literals given in prompt_md so hints referencing problem givens are not false-flagged."""
    givens: set[float] = set()
    for m in _NUMERIC_LITERAL_Or_RATIO_RE.finditer(prompt_md or ""):
        token = m.group(1).replace(" ", "")
        try:
            if "/" in token:
                num_s, den_s = token.split("/", 1)
                den = float(den_s)
                if abs(den) > 1e-12:
                    givens.add(round(float(num_s) / den, 6))
            else:
                givens.add(round(float(token), 6))
        except Exception:
            continue
    return givens


def hint_leaks_canonical_5vector(
    hint_text: str,
    canonical_answer: str,
    *,
    verification_witness_expr: str = "",
    prompt_md: str = "",
    variables: dict[str, float] | None = None,
    free_symbols: list[str] | None = None,
    answer_type: str = "symbolic",
) -> tuple[bool, str]:
    """5-Vector Zero-Leak Auditor returning (leaked: bool, leak_reason: str)."""
    h = (hint_text or "").strip()
    c = (canonical_answer or "").strip()
    w = (verification_witness_expr or "").strip()
    vars_dict = variables or {}
    syms_list = list(free_symbols or [])

    if not h or not c:
        return False, ""

    if _hint_leaks_answer(
        h,
        c,
        variables=vars_dict,
        free_symbols=syms_list,
        answer_type=answer_type,
    ):
        return True, f"leaks canonical_answer ({c!r}) via direct/normalized/SymPy span match"

    if w and len(w.strip()) >= 3 and w.strip() != c:
        if _hint_leaks_answer(
            h,
            w,
            variables=vars_dict,
            free_symbols=syms_list,
            answer_type=answer_type,
        ):
            return True, f"leaks verification_witness_expr ({w!r}) via direct/normalized/SymPy span match"

    try:
        c_norm = _normalize_math_input(c, blocked_suffixes=set(syms_list) | set(vars_dict.keys()))
        c_sym = safe_parse_expr(c_norm, vars_dict, set(syms_list))
        if not c_sym.free_symbols:
            c_val = float(c_sym.evalf())
            if math.isfinite(c_val):
                prompt_givens = _extract_prompt_numeric_givens(prompt_md)
                for m in _NUMERIC_LITERAL_Or_RATIO_RE.finditer(h):
                    tok = m.group(1).replace(" ", "")
                    try:
                        val = (
                            float(tok.split("/")[0]) / float(tok.split("/")[1])
                            if "/" in tok
                            else float(tok)
                        )
                    except Exception:
                        continue
                    if round(val, 6) in prompt_givens:
                        continue
                    tol = max(1e-4, abs(c_val) * 1e-3)
                    if abs(val - c_val) <= tol:
                        return (
                            True,
                            f"leaks numeric approximation {tok} (~={c_val:.6g}) of canonical_answer {c!r}",
                        )
    except Exception:
        pass

    for eq_match in re.finditer(r"=\s*([+-]?[A-Za-z0-9_*/^().+\- ]{2,60})", h):
        rhs_cand = eq_match.group(1).strip().rstrip(".,;:?)")
        if not rhs_cand or len(rhs_cand) < 2:
            continue
        try:
            ok_eq, _ = verify_math_equivalence(
                rhs_cand,
                c,
                variables=vars_dict,
                free_symbols=syms_list,
                answer_type=answer_type,
            )
            if ok_eq:
                return True, f"leaks canonical_answer via un-delimited RHS assignment '= {rhs_cand}'"
        except Exception:
            continue

    return False, ""


def verify_4step_socratic_ladder(
    raw_ladder: Any,
    canonical_answer: str,
    *,
    verification_witness_expr: str = "",
    prompt_md: str = "",
    variables: dict[str, float] | None = None,
    free_symbols: list[str] | None = None,
    answer_type: str = "symbolic",
) -> tuple[list[dict[str, Any]] | None, list[str], str | None]:
    """Validate the 4-Step Socratic Hint Ladder (Conceptual Anchor -> Structural Setup -> Intermediate Invariant -> Near-Terminal Check)."""
    if not isinstance(raw_ladder, list) or len(raw_ladder) != 4:
        count = len(raw_ladder) if isinstance(raw_ladder, list) else 0
        return None, [], f"requires exactly 4 socratic_hint_ladder steps (got {count})"

    validated_steps: list[dict[str, Any]] = []
    flat_texts: list[str] = []
    seen_texts: set[str] = set()

    for idx, expected_rung in enumerate(CANONICAL_RUNG_SEQUENCE):
        item = raw_ladder[idx]
        if isinstance(item, str):
            text = item.strip()
            rung_type: RungType = expected_rung
            label = CANONICAL_RUNG_LABELS[expected_rung]
            target_slot = DEFAULT_RUNG_SLOT_MAP[expected_rung]
        elif isinstance(item, dict):
            text = str(item.get("text") or item.get("hint_text") or "").strip()
            raw_rung = str(item.get("rung_type") or expected_rung).strip().lower()
            rung_type = expected_rung if raw_rung != expected_rung else expected_rung
            label = str(item.get("label") or CANONICAL_RUNG_LABELS[expected_rung]).strip()
            target_slot = int(item.get("target_section_slot") or DEFAULT_RUNG_SLOT_MAP[expected_rung])
        else:
            return None, [], f"socratic_hint_ladder[{idx}] is neither object nor string"

        if len(text) < 20 or len(text.split()) < 5:
            return None, [], f"socratic_hint_ladder[{idx}] ({expected_rung}) is too short ({len(text.split())} words)"

        norm_t = re.sub(r"\s+", " ", text.lower())
        if norm_t in seen_texts:
            return None, [], f"socratic_hint_ladder[{idx}] duplicates an earlier hint step"
        seen_texts.add(norm_t)

        leaked, leak_reason = hint_leaks_canonical_5vector(
            text,
            canonical_answer,
            verification_witness_expr=verification_witness_expr,
            prompt_md=prompt_md,
            variables=variables,
            free_symbols=free_symbols,
            answer_type=answer_type,
        )
        if leaked:
            return None, [], f"socratic_hint_ladder[{idx}] ({expected_rung}) {leak_reason}"

        validated_steps.append(
            {
                "level": idx + 1,
                "rung_type": rung_type,
                "label": label,
                "target_section_slot": max(1, min(8, target_slot)),
                "text": text,
                "unlocked": False,
            }
        )
        flat_texts.append(text)

    return validated_steps, flat_texts, None
