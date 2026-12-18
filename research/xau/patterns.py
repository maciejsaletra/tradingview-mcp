"""Streaming chart-pattern detection and breakout candidates.

The detector walks bar by bar. At bar t it may only use pivots confirmed at or before t
(pivot bar + right <= t) and prices up to t. A pattern is formed at the close of the bar
that confirms its newest pivot; breakouts are looked for from the NEXT bar on, and are
taken at the close of the breakout candle.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .pivots import find_pivots

TRIANGLE_KINDS = ("ascending_triangle", "descending_triangle", "symmetrical_triangle", "rising_wedge", "falling_wedge")
FLAG_KINDS = ("bull_flag", "bear_flag", "bull_pennant", "bear_pennant")
# direction in which each pattern is traded; symmetrical triangles trade both ways
CANONICAL_SIDES: dict[str, tuple[int, ...]] = {
    "ascending_triangle": (1,), "falling_wedge": (1,), "bull_flag": (1,), "bull_pennant": (1,),
    "descending_triangle": (-1,), "rising_wedge": (-1,), "bear_flag": (-1,), "bear_pennant": (-1,),
    "symmetrical_triangle": (1, -1),
}


@dataclass(frozen=True)
class Line:
    a: float  # price at bar index 0
    b: float  # slope per bar

    def at(self, i: float) -> float:
        return self.a + self.b * i


@dataclass(frozen=True)
class Pattern:
    kind: str
    start: int        # first pivot bar used
    last_pivot: int   # newest pivot bar used
    formed: int       # bar at whose close the pattern became known
    upper: Line
    lower: Line
    move: float       # measured move: pattern height at start (pole height for flags)
    n_pivots: int
    resid_atr: float  # worst pivot distance from its line, in ATR
    conv: float       # width at last pivot / width at start
    sides: tuple[int, ...]
    apex: float = float("inf")  # bar index where the two lines meet (inf for parallel lines)


def fit_line(idx: list[int], price: np.ndarray, tol: float) -> tuple[Line, list[int], float]:
    """Least-squares line through up to 3 pivots; falls back to the last 2 if the fit is poor."""
    x = np.asarray(idx, dtype=float)
    y = price[idx]
    if len(idx) > 2:
        b, a = np.polyfit(x, y, 1)
        resid = float(np.abs(y - (a + b * x)).max())
        if resid <= tol:
            return Line(float(a), float(b)), list(idx), resid
        idx, x, y = list(idx[-2:]), x[-2:], y[-2:]
    b = (y[1] - y[0]) / (x[1] - x[0])
    return Line(float(y[0] - b * x[0]), float(b)), list(idx), 0.0


def classify_triangle(du: float, dl: float, conv: float, p: dict[str, Any]) -> str | None:
    """du/dl: total drift of upper/lower line over the pattern, as a share of its height."""
    tol = p["flat_tol"]
    if conv >= p["max_convergence"]:
        return None
    if abs(du) <= tol and dl > tol:
        return "ascending_triangle"
    if abs(dl) <= tol and du < -tol:
        return "descending_triangle"
    if du < -tol and dl > tol:
        return "symmetrical_triangle"
    if du > tol and dl > tol:
        return "rising_wedge"
    if du < -tol and dl < -tol:
        return "falling_wedge"
    return None


def _build(
    t: int, highs: list[int], lows: list[int], o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray,
    atr: np.ndarray, cfg: dict[str, Any], mode: str,
) -> Pattern | None:
    p, f = cfg["pattern"], cfg["flag"]
    max_bars = f["max_bars"] if mode == "flag" else p["max_bars"]
    k = p["max_pivots_per_line"]
    hs = [i for i in highs[-k:] if i >= t - max_bars]
    ls = [i for i in lows[-k:] if i >= t - max_bars]
    a_t = atr[t]
    if len(hs) < 2 or len(ls) < 2 or not np.isfinite(a_t) or a_t <= 0:
        return None
    tol = p["fit_tol_atr"] * a_t
    upper, hs, r1 = fit_line(hs, h, tol)
    lower, ls, r2 = fit_line(ls, l, tol)
    start, last = min(hs[0], ls[0]), max(hs[-1], ls[-1])
    length = t - start
    w0, wl, wt = upper.at(start) - lower.at(start), upper.at(last) - lower.at(last), upper.at(t) - lower.at(t)
    if w0 <= 0 or wl <= 0 or wt <= 0:
        return None
    conv = wl / w0
    du, dl = upper.b * length / w0, lower.b * length / w0

    if mode == "triangle":
        if length < p["min_bars"] or w0 < p["min_height_atr"] * a_t:
            return None
        kind = classify_triangle(du, dl, conv, p)
        move, sides = w0, (1, -1)
    else:
        if not f["min_bars"] <= length <= f["max_bars"] or not np.isfinite(atr[start]):
            return None
        kind = None
        j0 = max(0, start - f["pole_max_bars"])
        if hs[0] < ls[0]:  # consolidation starts at a high: candidate bull pole
            pole = h[start] - l[j0:start + 1].min()
            ok = pole >= f["pole_min_atr"] * atr[start] and l[start:t + 1].min() >= h[start] - f["max_retrace"] * pole
            if ok and conv < f["parallel_lo"]:
                kind = "bull_pennant"
            elif ok and conv <= f["parallel_hi"] and du <= p["flat_tol"]:
                kind = "bull_flag"
            sides = (1,)
        else:
            pole = h[j0:start + 1].max() - l[start]
            ok = pole >= f["pole_min_atr"] * atr[start] and h[start:t + 1].max() <= l[start] + f["max_retrace"] * pole
            if ok and conv < f["parallel_lo"]:
                kind = "bear_pennant"
            elif ok and conv <= f["parallel_hi"] and dl >= -p["flat_tol"]:
                kind = "bear_flag"
            sides = (-1,)
        move = pole
    if kind is None:
        return None

    # quality gates (all default to "off"; the refinement study switches them on per variant)
    n_piv = len(hs) + len(ls)
    slope_cap = p.get("max_slope_atr", float("inf")) * a_t
    apex = (lower.a - upper.a) / (upper.b - lower.b) if upper.b < lower.b else float("inf")
    if n_piv < p.get("min_pivots", 4) or max(abs(upper.b), abs(lower.b)) > slope_cap:
        return None
    if (t - start) / (apex - start) > p.get("max_apex_frac", 1.0):
        return None

    # containment: closes must respect the lines while the pattern forms
    x = np.arange(start, t + 1)
    buf = cfg["entry"]["buffer_atr"] * a_t
    closes = c[start:t + 1]
    outside = (closes > upper.a + upper.b * x + buf) | (closes < lower.a + lower.b * x - buf)
    if outside[last - start:].any() or outside.mean() > p["max_outside_frac"]:
        return None
    return Pattern(kind, start, last, t, upper, lower, float(move), n_piv, max(r1, r2) / a_t, float(conv), sides, float(apex))


def detect_breakouts(
    o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, atr: np.ndarray, cfg: dict[str, Any], mode: str = "triangle",
    patterns_out: list[dict[str, Any]] | None = None, record_weak: bool = False,
) -> list[dict[str, Any]]:
    """Return one record per breakout candle (close beyond line + buffer).

    By default only candles that pass the body check are returned. With record_weak=True
    weak-body breakouts are returned too (body_ok=False) so the body rule can be studied.
    If `patterns_out` is given, every formed pattern is appended to it with its fate:
    breakout_long / breakout_short / weak_body / wrong_side / expired / apex / replaced / open.
    """
    pv = cfg["pivots"]
    left, right = (pv["flag_left"], pv["flag_right"]) if mode == "flag" else (pv["left"], pv["right"])
    is_high, is_low = find_pivots(h, l, left, right)
    buffer_atr, min_body = cfg["entry"]["buffer_atr"], cfg["entry"]["min_body_frac"]
    max_wait = cfg["pattern"]["max_wait_bars"]
    max_apex = cfg["pattern"].get("max_apex_frac", 1.0)
    highs: list[int] = []
    lows: list[int] = []
    active: Pattern | None = None
    consumed_at = -1
    out: list[dict[str, Any]] = []

    def close_pattern(pat: Pattern, fate: str, bar: int) -> None:
        if patterns_out is not None:
            patterns_out.append({
                "pattern": pat.kind, "start": pat.start, "formed": pat.formed, "last_pivot": pat.last_pivot,
                "end": bar, "fate": fate, "n_pivots": pat.n_pivots, "conv": pat.conv,
                "up_a": pat.upper.a, "up_b": pat.upper.b, "lo_a": pat.lower.a, "lo_b": pat.lower.b})

    for t in range(len(c)):
        piv = t - right  # the only pivot bar that becomes known at bar t
        if piv >= 0 and (is_high[piv] or is_low[piv]):
            if is_high[piv]:
                highs.append(piv)
            if is_low[piv]:
                lows.append(piv)
            if active is not None:
                close_pattern(active, "replaced", t)
            active = _build(t, highs, lows, o, h, l, c, atr, cfg, mode) if piv > consumed_at else None
            continue  # formation bar itself is never a breakout bar
        if active is None:
            continue
        up, lo = active.upper.at(t), active.lower.at(t)
        if t - active.formed > max_wait or up <= lo:
            close_pattern(active, "expired", t)
            active = None
            continue
        if (t - active.start) / (active.apex - active.start) > max_apex:
            close_pattern(active, "apex", t)  # too close to the apex: breakouts there are unreliable
            active = None
            continue
        buf = buffer_atr * atr[t]
        side = 1 if c[t] > up + buf else (-1 if c[t] < lo - buf else 0)
        if side == 0:
            continue
        rng = h[t] - l[t]
        body = (c[t] - o[t]) * side
        body_ok = bool(rng > 0 and body >= min_body * rng)
        if side not in active.sides:
            fate = "wrong_side"
        elif not body_ok:
            fate = "weak_body"
        else:
            fate = "breakout_long" if side > 0 else "breakout_short"
        if side in active.sides and (body_ok or record_weak):
            out.append({
                "bar": t, "side": side, "pattern": active.kind, "entry": float(c[t]), "atr": float(atr[t]),
                "line": float(up if side > 0 else lo), "opp_line": float(lo if side > 0 else up),
                "move": active.move, "start": active.start, "formed": active.formed, "last_pivot": active.last_pivot,
                "n_pivots": active.n_pivots, "resid_atr": active.resid_atr, "conv": active.conv,
                "body_frac": float(body / rng) if rng > 0 else 0.0, "body_ok": body_ok,
                "apex_frac": float((t - active.start) / (active.apex - active.start)),
                "up_a": active.upper.a, "up_b": active.upper.b, "lo_a": active.lower.a, "lo_b": active.lower.b,
            })
        close_pattern(active, fate, t)
        consumed_at, active = t, None  # first close beyond the line consumes the pattern
    if active is not None:
        close_pattern(active, "open", len(c) - 1)
    return out
