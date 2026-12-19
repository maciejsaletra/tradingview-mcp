"""Run 2: confluence zones. Implements research/fibo2/SPEC.md (signal detection only)."""
from __future__ import annotations

from typing import Any

import numpy as np

from research.fibo import engine as E

Q: dict[str, Any] = dict(
    width=3.0, max_width=6.0, reach=30.0, impulse=5.0, impulse_bars=24, window=12, die=1.0,
    fvg_min=0.5, sweep_over=1.0, sweep_bars=6, sweep_life=12, mss_lookback=12,
    stop_buf=1.0, stop_max=15.0, stop_min=3.0, tp_min_gap=0.5,
    fp_delta=0.10, fp_pad=1.0, fp_row=1.0, fp_stack=2, fp_abs_delta=0.25, fp_abs_vol=1.5, fp_vol_n=10,
)
RET, EXT = (0.5, 0.618), (1.272, 1.618)


def fib_levels(seq: list[tuple[str, float, int]], d: int) -> list[float]:
    """Fib levels for direction d from the last 4 legs of the alternating pivot sequence."""
    out: list[float] = []
    pts = seq[-5:]
    for a, b in zip(pts[:-1], pts[1:]):
        if (d == 1 and a[0] == "L" and b[0] == "H") or (d == -1 and a[0] == "H" and b[0] == "L"):
            leg = b[1] - a[1]
            out += [b[1] - k * leg for k in RET] + [a[1] + k * leg for k in EXT]
    return out


def build_zone(elems: list[tuple[float, float, str]], close: float, d: int) -> dict[str, Any] | None:
    """Nearest group of >= 2 source types on the far side of price. elems: (lo, hi, type)."""
    # work in a mirrored frame so that the long logic serves both directions
    fr = [((lo, hi) if d == 1 else (-hi, -lo)) + (t,) for lo, hi, t in elems]
    c = close * d
    fr = sorted((e for e in fr if e[1] < c and c - e[1] <= Q["reach"]), key=lambda e: -e[1])
    groups: list[list[tuple[float, float, str]]] = []
    for e in fr:
        if groups:
            g = groups[-1]
            glo, ghi = min(x[0] for x in g), max(x[1] for x in g)
            if glo - e[1] <= Q["width"] and ghi - min(glo, e[0]) <= Q["max_width"]:
                g.append(e)
                continue
        groups.append([e])
    for g in groups:
        types = sorted({x[2] for x in g})
        if len(types) >= 2:
            lo, hi = min(x[0] for x in g), max(x[1] for x in g)
            if d == -1:
                lo, hi = -hi, -lo
            return dict(zone_lo=lo, zone_hi=hi, sources="+".join(types), n_sources=len(types))
    return None


class Sweep:
    """Sweep-and-reclaim tracker for one liquidity level and one direction."""

    def __init__(self) -> None:
        self.level: float | None = None
        self.breach_i = -1
        self.active_until = -1
        self.dead = False

    def set_level(self, level: float | None) -> None:
        if level != self.level:
            self.level, self.breach_i, self.active_until, self.dead = level, -1, -1, False

    def update(self, i: int, d: int, high: float, low: float, close: float) -> None:
        if self.level is None or self.dead or self.active_until >= 0:
            return
        ext = low if d == 1 else high
        if self.breach_i < 0 and (self.level - ext) * d >= Q["sweep_over"]:
            self.breach_i = i
        if self.breach_i >= 0:
            if i - self.breach_i > Q["sweep_bars"]:
                self.dead = True
            elif (close - self.level) * d > 0:
                self.active_until = i + Q["sweep_life"]

    def active(self, i: int) -> bool:
        return self.level is not None and self.active_until >= i >= 0 and not self.dead


def _minute(ctx: E.Ctx, i: int) -> int:
    t = ctx.uk_close[i]
    return t.hour * 60 + t.minute


def session_extreme(ctx: E.Ctx, i: int, lo_m: int, hi_m: int) -> tuple[float, float] | None:
    """High/low of bars of bar i's UK date whose close minute lies in (lo_m, hi_m]."""
    day = ctx.uk_close[i].date()
    j, hi, lo = i, -np.inf, np.inf
    while j >= 0 and ctx.uk_close[j].date() == day:
        m = _minute(ctx, j)
        if lo_m < m <= hi_m:
            hi, lo = max(hi, ctx.h[j]), min(lo, ctx.l[j])
        j -= 1
    return (float(hi), float(lo)) if np.isfinite(hi) else None


def find_returns(ctx: E.Ctx, liq: str = "L1", end_min: int = 17 * 60) -> list[dict[str, Any]]:
    """One pass over the 5m bars; emits every return into a confluence zone."""
    m15 = E.resample(ctx.df, "15min")
    t15 = m15["timestamp"].dt.as_unit("ns").astype("int64").to_numpy()
    n = E.P["piv_15m"]
    events = sorted(
        (int(t15[j + n] + 15 * E.NS_MIN), int(t15[j]), typ, price)
        for j, typ, price in E.find_pivots(m15["high"].to_numpy(float), m15["low"].to_numpy(float), n)
    )
    seq: list[tuple[str, float, int]] = []
    ev = 0
    fvgs: dict[int, list[tuple[float, float, int]]] = {1: [], -1: []}       # (lo, hi, day)
    sweeps = {1: Sweep(), -1: Sweep()}
    pending: dict[str, Any] | None = None
    seen: list[tuple[Any, int, float, float]] = []
    out: list[dict[str, Any]] = []
    for i in range(len(ctx.c)):
        m = _minute(ctx, i)
        # 1) a return into the zone that was known at the previous close
        if pending is not None and 7 * 60 <= m <= end_min:
            z, d = pending, pending["direction"]
            touch = ctx.l[i] <= z["zone_hi"] if d == 1 else ctx.h[i] >= z["zone_lo"]
            a = max(0, i - Q["impulse_bars"])
            away = (ctx.h[a:i].max() - z["zone_hi"] if d == 1 else z["zone_lo"] - ctx.l[a:i].min()) if i > a else 0.0
            day = ctx.uk_close[i].date()
            dup = any(s[0] == day and s[1] == d and s[2] - Q["width"] <= z["zone_hi"] and z["zone_lo"] <= s[3] + Q["width"]
                      for s in seen)
            if touch and away >= Q["impulse"] and not dup:
                seen.append((day, d, z["zone_lo"], z["zone_hi"]))
                out.append(dict(z, r=i, first_touch_i=i - Q["mss_lookback"], liq=liq, dist_prev_close=z["dist"]))
        pending = None
        # 2) update state with bar i (now closed)
        while ev < len(events) and events[ev][0] <= ctx.t_close[i]:
            _, pt, typ, price = events[ev]
            ev += 1
            if seq and seq[-1][0] == typ:
                if (price > seq[-1][1]) if typ == "H" else (price < seq[-1][1]):
                    seq[-1] = (typ, price, pt)
            else:
                seq.append((typ, price, pt))
        day = int(ctx.day[i])
        k = ctx.day_order.index(day)
        prev_day = ctx.day_order[k - 1] if k > 0 else None
        for d in (1, -1):
            keep = []
            for lo, hi, fd in fvgs[d]:
                filled = ctx.l[i] <= lo if d == 1 else ctx.h[i] >= hi
                if not filled and fd in (day, prev_day):
                    keep.append((lo, hi, fd))
            fvgs[d] = keep
        if i >= 2:
            if ctx.l[i] - ctx.h[i - 2] >= Q["fvg_min"]:
                fvgs[1].append((float(ctx.h[i - 2]), float(ctx.l[i]), day))
            if ctx.l[i - 2] - ctx.h[i] >= Q["fvg_min"]:
                fvgs[-1].append((float(ctx.h[i]), float(ctx.l[i - 2]), day))
        prevp = E.day_profile(ctx, prev_day) if prev_day is not None else None
        for d in (1, -1):
            level = None
            if liq == "L1":
                if prevp:
                    level = prevp["low"] if d == 1 else prevp["high"]
            else:
                ex = None
                if 8 * 60 < m <= 13 * 60 + 20:
                    ex = session_extreme(ctx, i, 0, 8 * 60)
                elif 13 * 60 + 20 < m <= 17 * 60:
                    ex = session_extreme(ctx, i, 8 * 60, 13 * 60 + 20)
                elif 17 * 60 < m <= end_min:
                    ex = session_extreme(ctx, i, 13 * 60 + 20, 17 * 60)
                if ex:
                    level = ex[1] if d == 1 else ex[0]
            sweeps[d].set_level(level)
            sweeps[d].update(i, d, ctx.h[i], ctx.l[i], ctx.c[i])
        # 3) zone for the next bar
        if not (7 * 60 - 5 <= m < end_min):
            continue
        d = E.bias_at(ctx, int(ctx.t_close[i]))
        if d == 0:
            continue
        cur = E.day_profile(ctx, day, upto=i)
        elems: list[tuple[float, float, str]] = [(x, x, "F") for x in fib_levels(seq, d)]
        elems += [(lo, hi, "G") for lo, hi, _ in fvgs[d]]
        if prevp:
            elems += [(x, x, "P") for x in [prevp["poc"], prevp["val"] if d == 1 else prevp["vah"]] + list(prevp["hvn"])]
        if cur:
            elems += [(x, x, "P") for x in (cur["poc"], cur["val"] if d == 1 else cur["vah"])]
        if sweeps[d].active(i):
            elems.append((sweeps[d].level, sweeps[d].level, "S"))
        z = build_zone(elems, float(ctx.c[i]), d)
        if z:
            z["direction"] = d
            z["bias"] = d
            z["dist"] = (ctx.c[i] - z["zone_hi"]) if d == 1 else (z["zone_lo"] - ctx.c[i])
            pending = z
    return out


# ---------------------------------------------------------------- triggers
def price_trigger(ctx: E.Ctx, ret: dict[str, Any]) -> tuple[int, str] | None:
    d, r = ret["direction"], ret["r"]
    for k in range(r, min(r + Q["window"], len(ctx.c))):
        if (d == 1 and ctx.c[k] < ret["zone_lo"] - Q["die"]) or (d == -1 and ctx.c[k] > ret["zone_hi"] + Q["die"]):
            return None
        if E._mss(ctx, ret, k):
            return k, "mss"
        if E._engulf(ctx, ret, k):
            return k, "engulf"
    return None


def _stack(mask: float, nrows: float) -> int:
    m = int(mask) if not np.isnan(mask) else 0
    run = best = 0
    for b in range(min(int(nrows) if not np.isnan(nrows) else 0, 50)):
        run = run + 1 if (m >> b) & 1 else 0
        best = max(best, run)
    return best


def fp_reading(ctx: E.Ctx, ret: dict[str, Any], k: int) -> dict[str, Any] | None:
    """Footprint readings at candle k. None if any needed candle lacks footprint."""
    d, r = ret["direction"], ret["r"]
    need = range(min(r, k - 2), k + 1)
    rows = {q: ctx.fp.get(int(ctx.t_open[q])) for q in need if q >= 0}
    if any(v is None for v in rows.values()):
        return None
    zlo, zhi = ret["zone_lo"] - Q["fp_pad"], ret["zone_hi"] + Q["fp_pad"]
    with_rows = against_rows = 0
    cum = 0.0
    for q in range(r, k + 1):
        buy, sell, nrows, base, bmask, smask, _ = rows[q]
        cum += buy - sell
        for mask, side in ((bmask, 1), (smask, -1)):
            mm = int(mask) if not np.isnan(mask) else 0
            cnt = sum(1 for b in range(min(int(nrows) if not np.isnan(nrows) else 0, 50))
                      if (mm >> b) & 1 and base + b * Q["fp_row"] < zhi and base + (b + 1) * Q["fp_row"] > zlo)
            if side == d:
                with_rows += cnt
            else:
                against_rows += cnt
    opp_stack = max(_stack(rows[q][5] if d == 1 else rows[q][4], rows[q][2]) for q in range(max(k - 2, 0), k + 1))
    buy, sell, _, _, _, _, poc = rows[k]
    vol = buy + sell
    prev = [ctx.fp.get(int(ctx.t_open[x])) for x in range(max(0, k - Q["fp_vol_n"]), k)]
    pv = [p[0] + p[1] for p in prev if p is not None]
    vr = vol / np.mean(pv) if pv and np.mean(pv) > 0 else np.nan
    dr = (buy - sell) / vol if vol > 0 else 0.0
    body = ctx.c[k] - ctx.o[k]
    absorb = ""
    if vr == vr and vr >= Q["fp_abs_vol"]:
        if dr >= Q["fp_abs_delta"] and body <= 0:
            absorb = "buying absorbed"
        elif dr <= -Q["fp_abs_delta"] and body >= 0:
            absorb = "selling absorbed"
    aligned = dr * d >= Q["fp_delta"]
    return dict(
        fp_delta=buy - sell, fp_delta_ratio=round(dr, 3), fp_cum_delta=cum, fp_with_imb_rows=with_rows,
        fp_against_imb_rows=against_rows, fp_opp_stack=opp_stack, fp_absorption=absorb,
        fp_poc_vs_zone="na" if np.isnan(poc) else "below" if poc < ret["zone_lo"] else "above" if poc > ret["zone_hi"] else "inside",
        fp_vol_ratio=round(vr, 2) if vr == vr else np.nan,
        fp_aligned=bool(aligned), fp_imbalance=with_rows >= 1, fp_no_opp_stack=opp_stack < Q["fp_stack"],
        fp_pass=bool(aligned and with_rows >= 1 and opp_stack < Q["fp_stack"]),
    )


def fp_trigger(ctx: E.Ctx, ret: dict[str, Any]) -> int | None:
    d, r = ret["direction"], ret["r"]
    for k in range(r, min(r + Q["window"], len(ctx.c))):
        if (d == 1 and ctx.c[k] < ret["zone_lo"] - Q["die"]) or (d == -1 and ctx.c[k] > ret["zone_hi"] + Q["die"]):
            return None
        f = fp_reading(ctx, ret, k)
        if f is not None and f["fp_pass"]:
            return k
    return None


def plan(ctx: E.Ctx, ret: dict[str, Any], k: int) -> dict[str, Any]:
    """Entry, stop and targets at the close of bar k (no outcome)."""
    d = ret["direction"]
    entry = float(ctx.c[k])
    stop = ret["zone_lo"] - Q["stop_buf"] if d == 1 else ret["zone_hi"] + Q["stop_buf"]
    dist = (entry - stop) * d
    out: dict[str, Any] = dict(k=k, entry=entry, stop=stop, dist=dist, tp1=np.nan, tp2=np.nan,
                               session=E.in_session(ctx, k), skip="")
    if not out["session"]:
        out["skip"] = "outside session"
    elif E.near_news(ctx, k):
        out["skip"] = "news"
    elif dist > Q["stop_max"]:
        out["skip"] = "stop too wide"
    elif dist < Q["stop_min"]:
        out["skip"] = "stop too tight"
    if out["skip"]:
        return out
    lv = E.levels_at(ctx, k)
    s = ctx.day_start[int(ctx.day[k])]
    day_hi, day_lo = ctx.h[s:k + 1].max(), ctx.l[s:k + 1].min()
    for key, broken in (("pdh", day_hi), ("pdl", day_lo)):
        if lv[key] is not None and ((broken > lv[key]) if key == "pdh" else (broken < lv[key])):
            lv[key] = None
    if lv["asia_h"] is not None:
        j, hi, lo = k, -np.inf, np.inf
        while j >= 0 and ctx.uk_close[j].date() == ctx.uk_close[k].date() and _minute(ctx, j) > 7 * 60:
            hi, lo = max(hi, ctx.h[j]), min(lo, ctx.l[j])
            j -= 1
        if hi > lv["asia_h"]:
            lv["asia_h"] = None
        if lo < lv["asia_l"]:
            lv["asia_l"] = None
    all_lv = [lv[x] for x in ("pdh", "pdl", "ppoc", "pvah", "pval", "cpoc", "cvah", "cval", "asia_h", "asia_l")
              if lv[x] is not None] + list(lv["phvn"])
    ahead = sorted((x - entry) * d for x in all_lv if (x - entry) * d >= Q["tp_min_gap"])
    if not ahead:
        out["skip"] = "no target"
    elif ahead[0] < dist:
        out["skip"] = "TP1 under 1R"
    else:
        out["tp1"] = entry + d * ahead[0]
        liq = [lv[x] for x in ("pdh", "pdl", "pvah", "pval", "cvah", "cval", "asia_h", "asia_l") if lv[x] is not None]
        nxt = sorted((x - entry) * d for x in liq if (x - entry) * d > ahead[0] + 1e-9)
        if nxt:
            out["tp2"] = entry + d * nxt[0]
    return out


# ---------------------------------------------------------------- run 2b
SUBWINDOWS = (("08:00-11:30", 480, 690), ("11:30-13:20", 690, 800), ("13:20-17:00", 800, 1020), ("17:00-20:30", 1020, 1230))
END_2B = 20 * 60 + 30
LARGE_HVN = 2.0


def subwindow(ctx: E.Ctx, k: int) -> str:
    """Sub-window of the entry candle's close; the first window includes 08:00 itself."""
    m = _minute(ctx, k)
    if m == 480:
        return SUBWINDOWS[0][0]
    for name, lo, hi in SUBWINDOWS:
        if lo < m <= hi:
            return name
    return ""


def large_hvns(ctx: E.Ctx, day: int) -> list[float]:
    """Bin centres of a completed CME day that are local maxima with >= LARGE_HVN x mean volume."""
    key = ("large", day)
    if key not in ctx._prof:
        s = ctx.day_start[day]
        k = ctx.day_order.index(day)
        e = ctx.day_start[ctx.day_order[k + 1]] if k + 1 < len(ctx.day_order) else len(ctx.c)
        b = E.P["bin"]
        h, l, v = ctx.h[s:e], ctx.l[s:e], ctx.v[s:e]
        i0 = int(np.floor(l.min() / b))
        hist = np.zeros(int(np.floor(h.max() / b)) - i0 + 1)
        for hh, ll, vv in zip(h, l, v):
            a, z = int(np.floor(ll / b)), int(np.floor(hh / b))
            if hh <= ll or a == z:
                hist[a - i0] += vv
                continue
            for q in range(a, z + 1):
                ov = min(hh, (q + 1) * b) - max(ll, q * b)
                if ov > 0:
                    hist[q - i0] += vv * ov / (hh - ll)
        mean = hist[hist > 0].mean() if (hist > 0).any() else 0.0
        ctx._prof[key] = [(i0 + q + 0.5) * b for q in range(1, len(hist) - 1)
                          if hist[q] > hist[q - 1] and hist[q] > hist[q + 1] and hist[q] >= LARGE_HVN * mean > 0]
    return ctx._prof[key]


def target_levels(ctx: E.Ctx, k: int) -> dict[str, Any]:
    """Levels known at the close of bar k with broken day / Asia extremes removed."""
    lv = E.levels_at(ctx, k)
    s = ctx.day_start[int(ctx.day[k])]
    if lv["pdh"] is not None and ctx.h[s:k + 1].max() > lv["pdh"]:
        lv["pdh"] = None
    if lv["pdl"] is not None and ctx.l[s:k + 1].min() < lv["pdl"]:
        lv["pdl"] = None
    if lv["asia_h"] is not None:
        j, hi, lo = k, -np.inf, np.inf
        while j >= 0 and ctx.uk_close[j].date() == ctx.uk_close[k].date() and _minute(ctx, j) > 7 * 60:
            hi, lo = max(hi, ctx.h[j]), min(lo, ctx.l[j])
            j -= 1
        if hi > lv["asia_h"]:
            lv["asia_h"] = None
        if lo < lv["asia_l"]:
            lv["asia_l"] = None
    return lv


def plan_b(ctx: E.Ctx, ret: dict[str, Any], k: int) -> dict[str, Any]:
    """Run 2b plan: TP1 is the nearest level at or beyond 1R; continuous 08:00-20:30 window."""
    d = ret["direction"]
    entry = float(ctx.c[k])
    stop = ret["zone_lo"] - Q["stop_buf"] if d == 1 else ret["zone_hi"] + Q["stop_buf"]
    dist = (entry - stop) * d
    out: dict[str, Any] = dict(k=k, entry=entry, stop=stop, dist=dist, tp1=np.nan, tp2=np.nan, near_level=np.nan,
                               tp1_type="", tp2_type="", session=subwindow(ctx, k), skip="")
    if not out["session"]:
        out["skip"] = "outside session"
    elif E.near_news(ctx, k):
        out["skip"] = "news"
    elif dist > Q["stop_max"]:
        out["skip"] = "stop too wide"
    elif dist < Q["stop_min"]:
        out["skip"] = "stop too tight"
    if out["skip"]:
        return out
    lv = target_levels(ctx, k)
    named = [(lv[x], x) for x in ("pdh", "pdl", "ppoc", "pvah", "pval", "cpoc", "cvah", "cval", "asia_h", "asia_l")
             if lv[x] is not None] + [(x, "phvn") for x in lv["phvn"]]
    ahead = sorted(((x - entry) * d, name) for x, name in named if (x - entry) * d >= Q["tp_min_gap"])
    near = [a for a in ahead if a[0] < dist]
    far = [a for a in ahead if a[0] >= dist]
    if near:
        out["near_level"] = entry + d * near[0][0]
    if not far:
        out["skip"] = "no level at 1R or beyond"
        return out
    g1, out["tp1_type"] = far[0]
    day = int(ctx.day[k])
    q = ctx.day_order.index(day)
    big = large_hvns(ctx, ctx.day_order[q - 1]) if q > 0 else []
    if any(Q["tp_min_gap"] <= (x - entry) * d < g1 - 1e-9 for x in big):
        out["skip"] = "large HVN before TP1"
        return out
    out["tp1"] = entry + d * g1
    nxt = [a for a in far if a[0] > g1 + 1e-9 and a[1] in ("pdh", "pdl", "pvah", "pval", "cvah", "cval", "asia_h", "asia_l")]
    if nxt:
        out["tp2"], out["tp2_type"] = entry + d * nxt[0][0], nxt[0][1]
    return out
