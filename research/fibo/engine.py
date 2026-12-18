"""Fib cluster + FVG + volume profile + footprint test engine.

Implements research/fibo/SPEC.md. Every decision at a 5m bar uses only bars that have
closed by that bar's close; pivots are used only after their confirmation bar closes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

UK = "Europe/London"
NY = "America/New_York"
NS_MIN = 60 * 10**9

P: dict[str, Any] = dict(
    piv_1h=3, piv_15m=5, piv_5m=2,
    ext=(1.272, 1.618), ret=(0.5, 0.618),
    zone_die=1.0, zone_life_h=48, impulse=5.0, window=12,
    fvg_min=0.5, bin=1.0, va=0.70, hvn_mult=1.5, near=3.0,
    mss_body=0.6, mss_prev=3,
    stop_buf=1.0, stop_max=15.0, stop_min=3.0, tp_min_gap=0.5, tp1_frac=0.5,
    cost_points=1.2, news_min=5, max_trades_day=3, max_consec_losses=2,
    windows=(("08:00", "11:30"), ("13:20", "17:00")), flat="21:50",
    fp_row=1.0, fp_zone_pad=1.0, fp_delta=0.10, fp_abs_delta=0.25, fp_abs_vol=1.5,
    fp_vol_n=10, boot=5000, seed=12345,
)


# ---------------------------------------------------------------- data helpers
def load_bars(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.sort_values("timestamp").drop_duplicates("timestamp").reset_index(drop=True)
    return df[["timestamp", "open", "high", "low", "close", "volume"]]


def resample(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    g = df.set_index("timestamp").resample(rule, label="left", closed="left")
    out = g.agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    return out.dropna(subset=["open"]).reset_index()


def find_pivots(high: np.ndarray, low: np.ndarray, n: int) -> list[tuple[int, str, float]]:
    """(index, 'H'|'L', price). A pivot at j is usable only after bar j+n closes."""
    out: list[tuple[int, str, float]] = []
    for j in range(n, len(high) - n):
        if high[j] > high[j - n:j].max() and high[j] >= high[j + 1:j + n + 1].max():
            out.append((j, "H", float(high[j])))
        if low[j] < low[j - n:j].min() and low[j] <= low[j + 1:j + n + 1].min():
            out.append((j, "L", float(low[j])))
    return out


def fib_zone(direction: int, a: float, b: float, c: float, d: float) -> tuple[float, float] | None:
    """Long: a=L1 b=H1 c=L2 d=H2. Short: a=H1 b=L1 c=H2 d=L2. Returns (lo, hi) or None."""
    if direction == 1:
        if not (d > b > a and d > c):
            return None
        e = sorted(a + k * (b - a) for k in P["ext"])
        r = sorted(d - k * (d - c) for k in P["ret"])
    else:
        if not (d < b < a and d < c):
            return None
        e = sorted(a - k * (a - b) for k in P["ext"])
        r = sorted(d + k * (c - d) for k in P["ret"])
    lo, hi = max(e[0], r[0]), min(e[1], r[1])
    return (lo, hi) if hi > lo else None


def profile(high: np.ndarray, low: np.ndarray, vol: np.ndarray) -> dict[str, Any] | None:
    """Volume profile with fixed bins; bar volume spread evenly over the bar's range."""
    b = P["bin"]
    if len(high) == 0 or vol.sum() <= 0:
        return None
    i0 = int(np.floor(low.min() / b))
    i1 = int(np.floor(high.max() / b))
    hist = np.zeros(i1 - i0 + 1)
    for h, l, v in zip(high, low, vol):
        if v <= 0:
            continue
        a, z = int(np.floor(l / b)), int(np.floor(h / b))
        if h <= l or a == z:
            hist[a - i0] += v
            continue
        for k in range(a, z + 1):
            ov = min(h, (k + 1) * b) - max(l, k * b)
            if ov > 0:
                hist[k - i0] += v * ov / (h - l)
    pk = int(hist.argmax())
    lo = hi = pk
    acc, tot = hist[pk], hist.sum()
    while acc < P["va"] * tot and (lo > 0 or hi < len(hist) - 1):
        up = hist[hi + 1] if hi < len(hist) - 1 else -1.0
        dn = hist[lo - 1] if lo > 0 else -1.0
        if up >= dn:
            hi += 1
            acc += up
        else:
            lo -= 1
            acc += dn
    mean = hist[hist > 0].mean()
    hvn = [
        (i0 + k + 0.5) * b for k in range(1, len(hist) - 1)
        if hist[k] > hist[k - 1] and hist[k] > hist[k + 1] and hist[k] >= P["hvn_mult"] * mean
    ]
    return dict(poc=(i0 + pk + 0.5) * b, vah=(i0 + hi + 1) * b, val=(i0 + lo) * b, hvn=hvn,
                high=float(high.max()), low=float(low.min()))


@dataclass
class Zone:
    zid: int
    direction: int
    lo: float
    hi: float
    formed_i: int
    anchor_ns: int          # time of L2 (long) / H2 (short): FVG must form after it
    extreme: float          # H2 (long) / L2 (short)
    expiry_ns: int
    state: int = 0          # 0 waiting first touch, 1 touched, 2 impulse seen
    first_touch_i: int = -1
    alive: bool = True


@dataclass
class Ctx:
    df: pd.DataFrame
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    t_open: np.ndarray
    t_close: np.ndarray
    uk_close: pd.DatetimeIndex
    day: np.ndarray
    day_start: dict[int, int] = field(default_factory=dict)
    day_order: list[int] = field(default_factory=list)
    piv5: list[tuple[int, str, float]] = field(default_factory=list)
    bias_h: tuple[np.ndarray, np.ndarray] = (np.array([]), np.array([]))
    bias_l: tuple[np.ndarray, np.ndarray] = (np.array([]), np.array([]))
    news_ns: np.ndarray = field(default_factory=lambda: np.array([], dtype="int64"))
    fp: dict[int, tuple] = field(default_factory=dict)
    _prof: dict[int, Any] = field(default_factory=dict)


def make_ctx(df5: pd.DataFrame, news: pd.DataFrame | None = None, fp: pd.DataFrame | None = None) -> Ctx:
    ts = df5["timestamp"]
    t_open = ts.astype("int64").to_numpy() if str(ts.dtype).endswith("ns, UTC]") else ts.dt.as_unit("ns").astype("int64").to_numpy()
    t_close = t_open + 5 * NS_MIN
    uk_close = pd.DatetimeIndex(pd.to_datetime(t_close, utc=True)).tz_convert(UK)
    ny = ts.dt.tz_convert(NY) + pd.Timedelta(hours=6)
    day = np.array([d.toordinal() for d in ny.dt.date])
    ctx = Ctx(df5, *(df5[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")),
              t_open, t_close, uk_close, day)
    for i, d in enumerate(day):
        if d not in ctx.day_start:
            ctx.day_start[d] = i
            ctx.day_order.append(d)
    ctx.piv5 = find_pivots(ctx.h, ctx.l, P["piv_5m"])
    h1 = resample(df5, "1h")
    t1 = h1["timestamp"].dt.as_unit("ns").astype("int64").to_numpy()
    n = P["piv_1h"]
    ph, pl = [], []
    for j, typ, price in find_pivots(h1["high"].to_numpy(float), h1["low"].to_numpy(float), n):
        conf = t1[j + n] + 60 * NS_MIN
        (ph if typ == "H" else pl).append((conf, price))
    ctx.bias_h = (np.array([x[0] for x in ph], dtype="int64"), np.array([x[1] for x in ph]))
    ctx.bias_l = (np.array([x[0] for x in pl], dtype="int64"), np.array([x[1] for x in pl]))
    if news is not None and len(news):
        ctx.news_ns = np.sort(pd.to_datetime(news["datetime_utc"], utc=True).dt.as_unit("ns").astype("int64").to_numpy())
    if fp is not None and len(fp):
        f = fp.copy()
        f["timestamp"] = pd.to_datetime(f["timestamp"], utc=True)
        tt = f["timestamp"].dt.as_unit("ns").astype("int64").to_numpy()
        for k, row in zip(tt, f[["buy", "sell", "nrows", "base", "bmask", "smask", "poc"]].to_numpy(float)):
            if not np.isnan(row[0]) and not np.isnan(row[1]):
                ctx.fp[int(k)] = tuple(row)
    return ctx


def bias_at(ctx: Ctx, t_ns: int) -> int:
    kh = int(np.searchsorted(ctx.bias_h[0], t_ns, side="right"))
    kl = int(np.searchsorted(ctx.bias_l[0], t_ns, side="right"))
    if kh < 2 or kl < 2:
        return 0
    hh = ctx.bias_h[1][kh - 1] > ctx.bias_h[1][kh - 2]
    hl = ctx.bias_l[1][kl - 1] > ctx.bias_l[1][kl - 2]
    lh = ctx.bias_h[1][kh - 1] < ctx.bias_h[1][kh - 2]
    ll = ctx.bias_l[1][kl - 1] < ctx.bias_l[1][kl - 2]
    return 1 if (hh and hl) else -1 if (lh and ll) else 0


def day_profile(ctx: Ctx, day: int, upto: int | None = None) -> dict[str, Any] | None:
    """Profile of a CME day; `upto` (inclusive bar index) gives the developing profile."""
    s = ctx.day_start[day]
    if upto is None:
        if day not in ctx._prof:
            k = ctx.day_order.index(day)
            e = ctx.day_start[ctx.day_order[k + 1]] if k + 1 < len(ctx.day_order) else len(ctx.c)
            ctx._prof[day] = profile(ctx.h[s:e], ctx.l[s:e], ctx.v[s:e])
        return ctx._prof[day]
    return profile(ctx.h[s:upto + 1], ctx.l[s:upto + 1], ctx.v[s:upto + 1])


def levels_at(ctx: Ctx, i: int) -> dict[str, Any]:
    """All profile / liquidity levels known at the close of bar i."""
    d = int(ctx.day[i])
    k = ctx.day_order.index(d)
    prev = day_profile(ctx, ctx.day_order[k - 1]) if k > 0 else None
    cur = day_profile(ctx, d, upto=i)
    out: dict[str, Any] = dict(pdh=None, pdl=None, ppoc=None, pvah=None, pval=None, phvn=[],
                               cpoc=None, cvah=None, cval=None, asia_h=None, asia_l=None)
    if prev:
        out.update(pdh=prev["high"], pdl=prev["low"], ppoc=prev["poc"], pvah=prev["vah"],
                   pval=prev["val"], phvn=prev["hvn"])
    if cur:
        out.update(cpoc=cur["poc"], cvah=cur["vah"], cval=cur["val"])
    uk = ctx.uk_close[i]
    if uk.hour >= 7:
        j = i
        hi, lo = -np.inf, np.inf
        while j >= 0 and ctx.uk_close[j].date() == uk.date():
            m = ctx.uk_close[j].hour * 60 + ctx.uk_close[j].minute
            if 0 < m <= 7 * 60:
                hi, lo = max(hi, ctx.h[j]), min(lo, ctx.l[j])
            j -= 1
        if np.isfinite(hi):
            out.update(asia_h=float(hi), asia_l=float(lo))
    return out


def has_fvg(ctx: Ctx, z: Zone, r: int) -> bool:
    """Unfilled 5m FVG in the trade direction, formed after the anchor, overlapping the zone."""
    i = r - 1
    while i >= 2 and ctx.t_open[i - 2] >= z.anchor_ns:
        if z.direction == 1:
            lo, hi = ctx.h[i - 2], ctx.l[i]
            ok = hi - lo >= P["fvg_min"] and (i + 1 >= r or ctx.l[i + 1:r].min() > lo)
        else:
            lo, hi = ctx.h[i], ctx.l[i - 2]
            ok = hi - lo >= P["fvg_min"] and (i + 1 >= r or ctx.h[i + 1:r].max() < hi)
        if ok and hi >= z.lo and lo <= z.hi:
            return True
        i -= 1
    return False


def near_profile(z: Zone, lv: dict[str, Any]) -> bool:
    keys = ("ppoc", "cpoc", "pval", "cval") if z.direction == 1 else ("ppoc", "cpoc", "pvah", "cvah")
    cands = [lv[k] for k in keys if lv[k] is not None] + list(lv["phvn"])
    return any(max(z.lo - x, x - z.hi, 0.0) <= P["near"] for x in cands)


# ---------------------------------------------------------------- zones and returns
def find_returns(ctx: Ctx) -> tuple[list[dict[str, Any]], list[Zone]]:
    """Walk the 5m bars once; emit every return to a zone with its qualifier flags."""
    m15 = resample(ctx.df, "15min")
    t15 = m15["timestamp"].dt.as_unit("ns").astype("int64").to_numpy()
    n = P["piv_15m"]
    events = sorted(
        (int(t15[j + n] + 15 * NS_MIN), int(t15[j]), typ, price)
        for j, typ, price in find_pivots(m15["high"].to_numpy(float), m15["low"].to_numpy(float), n)
    )
    seq: list[tuple[str, float, int]] = []
    active: dict[int, Zone | None] = {1: None, -1: None}
    zones: list[Zone] = []
    returns: list[dict[str, Any]] = []
    ev = 0
    for i in range(len(ctx.c)):
        for d in (1, -1):
            z = active[d]
            if z is None or not z.alive or i <= z.formed_i:
                continue
            if ctx.t_close[i] > z.expiry_ns or (d == 1 and ctx.c[i] < z.lo - P["zone_die"]) \
                    or (d == -1 and ctx.c[i] > z.hi + P["zone_die"]):
                z.alive = False
                continue
            touch = ctx.l[i] <= z.hi and ctx.h[i] >= z.lo
            if z.state == 0:
                if touch:
                    z.state, z.first_touch_i = 1, i
            elif z.state == 1:
                if (d == 1 and ctx.c[i] >= z.hi + P["impulse"]) or (d == -1 and ctx.c[i] <= z.lo - P["impulse"]):
                    z.state = 2
            elif touch:
                z.state = 1
                lv = levels_at(ctx, i)
                returns.append(dict(
                    zid=z.zid, direction=d, zone_lo=z.lo, zone_hi=z.hi, r=i, first_touch_i=z.first_touch_i,
                    bias=bias_at(ctx, int(ctx.t_close[i])), fvg=has_fvg(ctx, z, i), profile=near_profile(z, lv),
                ))
        while ev < len(events) and events[ev][0] <= ctx.t_close[i]:
            _, pt, typ, price = events[ev]
            ev += 1
            if seq and seq[-1][0] == typ:
                better = price > seq[-1][1] if typ == "H" else price < seq[-1][1]
                if not better:
                    continue
                seq[-1] = (typ, price, pt)
            else:
                seq.append((typ, price, pt))
            d = 1 if typ == "H" else -1
            old = active[d]
            if old is not None and old.alive and ((d == 1 and price > old.extreme) or (d == -1 and price < old.extreme)):
                old.alive = False
            if len(seq) >= 4:
                a, b, c2, e = seq[-4], seq[-3], seq[-2], seq[-1]
                zz = fib_zone(d, a[1], b[1], c2[1], e[1])
                if zz:
                    if old is not None:
                        old.alive = False
                    z = Zone(len(zones), d, zz[0], zz[1], i, c2[2], e[1],
                             int(ctx.t_close[i] + P["zone_life_h"] * 60 * NS_MIN))
                    zones.append(z)
                    active[d] = z
    return returns, zones


# ---------------------------------------------------------------- triggers
def _mss(ctx: Ctx, ret: dict[str, Any], k: int) -> bool:
    d = ret["direction"]
    rng = ctx.h[k] - ctx.l[k]
    if rng <= 0 or k < P["mss_prev"]:
        return False
    body = (ctx.c[k] - ctx.o[k]) * d
    if body < P["mss_body"] * rng:
        return False
    if not all(rng > ctx.h[k - q] - ctx.l[k - q] for q in range(1, P["mss_prev"] + 1)):
        return False
    want = "H" if d == 1 else "L"
    level = None
    for j, typ, price in reversed(ctx.piv5):
        if j + P["piv_5m"] > k - 1:
            continue
        if j < ret["first_touch_i"]:
            break
        if typ == want:
            level = price
            break
    return level is not None and (ctx.c[k] - level) * d > 0


def _engulf(ctx: Ctx, ret: dict[str, Any], k: int) -> bool:
    d = ret["direction"]
    if k < 1 or (ctx.c[k] - ctx.o[k]) * d <= 0 or (ctx.c[k - 1] - ctx.o[k - 1]) * d >= 0:
        return False
    if d == 1:
        eng = ctx.o[k] <= ctx.c[k - 1] and ctx.c[k] >= ctx.o[k - 1]
    else:
        eng = ctx.o[k] >= ctx.c[k - 1] and ctx.c[k] <= ctx.o[k - 1]
    lo, hi = ret["zone_lo"], ret["zone_hi"]
    in_zone = any(ctx.l[q] <= hi and ctx.h[q] >= lo for q in (k, k - 1))
    return bool(eng and in_zone)


def fp_reading(ctx: Ctx, ret: dict[str, Any], k: int) -> dict[str, Any] | None:
    """Footprint readings for the window return bar..k. None if any bar lacks footprint."""
    d, r = ret["direction"], ret["r"]
    zlo, zhi = ret["zone_lo"] - P["fp_zone_pad"], ret["zone_hi"] + P["fp_zone_pad"]
    rows = [ctx.fp.get(int(ctx.t_open[q])) for q in range(r, k + 1)]
    if any(x is None for x in rows):
        return None
    n_buy = n_sell = stack_buy = stack_sell = 0
    opp = sup = 0
    cum = 0.0
    for q, (buy, sell, nrows, base, bmask, smask, _poc) in zip(range(r, k + 1), rows):
        cum += buy - sell
        for mask, which in ((bmask, "b"), (smask, "s")):
            run = best = cnt = 0
            m = int(mask) if not np.isnan(mask) else 0
            for i in range(min(int(nrows) if not np.isnan(nrows) else 0, 50)):
                lo = base + i * P["fp_row"]
                on = (m >> i) & 1 and lo < zhi and lo + P["fp_row"] > zlo
                run = run + 1 if on else 0
                best = max(best, run)
                cnt += 1 if on else 0
            if which == "b":
                n_buy, stack_buy = n_buy + cnt, max(stack_buy, best)
            else:
                n_sell, stack_sell = n_sell + cnt, max(stack_sell, best)
        vol = buy + sell
        prev = [ctx.fp.get(int(ctx.t_open[x])) for x in range(max(0, q - P["fp_vol_n"]), q)]
        pv = [p[0] + p[1] for p in prev if p is not None]
        if vol > 0 and pv and vol >= P["fp_abs_vol"] * np.mean(pv):
            ratio = (buy - sell) / vol
            if ratio >= P["fp_abs_delta"] and ctx.c[q] <= ctx.o[q]:
                opp, sup = opp + (d == 1), sup + (d == -1)
            if ratio <= -P["fp_abs_delta"] and ctx.c[q] >= ctx.o[q]:
                opp, sup = opp + (d == -1), sup + (d == 1)
    buy, sell, _, _, _, _, poc = rows[-1]
    vol = buy + sell
    prev = [ctx.fp.get(int(ctx.t_open[x])) for x in range(max(0, k - P["fp_vol_n"]), k)]
    pv = [p[0] + p[1] for p in prev if p is not None]
    dr = (buy - sell) / vol if vol > 0 else 0.0
    with_imb, against_imb = (n_buy, n_sell) if d == 1 else (n_sell, n_buy)
    aligned = dr * d >= P["fp_delta"]
    return dict(
        fp_delta=buy - sell, fp_delta_ratio=round(dr, 3), fp_cum_delta=cum,
        fp_buy_imb_rows=n_buy, fp_sell_imb_rows=n_sell, fp_buy_stack=stack_buy, fp_sell_stack=stack_sell,
        fp_opp_absorption=int(opp), fp_sup_absorption=int(sup),
        fp_poc_vs_zone="na" if np.isnan(poc) else "below" if poc < ret["zone_lo"] else "above" if poc > ret["zone_hi"] else "inside",
        fp_vol_ratio=round(vol / np.mean(pv), 2) if pv and np.mean(pv) > 0 else np.nan,
        fp_aligned=bool(aligned), fp_imbalance=bool(with_imb >= 1), fp_no_opp_abs=bool(opp == 0),
        fp_pass=bool(aligned and with_imb >= 1 and opp == 0), fp_against_imb_rows=against_imb,
    )


def find_trigger(ctx: Ctx, ret: dict[str, Any], kind: str) -> int | None:
    d, r = ret["direction"], ret["r"]
    for k in range(r, min(r + P["window"], len(ctx.c))):
        if (d == 1 and ctx.c[k] < ret["zone_lo"] - P["zone_die"]) or (d == -1 and ctx.c[k] > ret["zone_hi"] + P["zone_die"]):
            return None
        if kind == "none":
            return k
        if kind == "mss" and _mss(ctx, ret, k):
            return k
        if kind == "engulf" and _engulf(ctx, ret, k):
            return k
        if kind == "fp":
            f = fp_reading(ctx, ret, k)
            if f is not None and f["fp_pass"]:
                return k
    return None


# ---------------------------------------------------------------- trade plan and simulation
def in_session(ctx: Ctx, k: int) -> str:
    t = ctx.uk_close[k]
    m = t.hour * 60 + t.minute
    for name, (a, b) in zip(("morning", "afternoon"), P["windows"]):
        lo = int(a[:2]) * 60 + int(a[3:])
        hi = int(b[:2]) * 60 + int(b[3:])
        if lo <= m <= hi:
            return name
    return ""


def near_news(ctx: Ctx, k: int) -> bool:
    if not len(ctx.news_ns):
        return False
    t = ctx.t_close[k]
    j = int(np.searchsorted(ctx.news_ns, t))
    return any(abs(int(ctx.news_ns[q]) - int(t)) <= P["news_min"] * NS_MIN for q in (j - 1, j) if 0 <= q < len(ctx.news_ns))


def plan(ctx: Ctx, ret: dict[str, Any], k: int) -> dict[str, Any]:
    """Entry, stop and targets at the close of bar k; `skip` says why a signal is not tradable."""
    d = ret["direction"]
    entry = float(ctx.c[k])
    stop = ret["zone_lo"] - P["stop_buf"] if d == 1 else ret["zone_hi"] + P["stop_buf"]
    dist = (entry - stop) * d
    out: dict[str, Any] = dict(k=k, entry=entry, stop=stop, dist=dist, tp1=np.nan, tp2=np.nan,
                               session=in_session(ctx, k), skip="")
    if not out["session"]:
        out["skip"] = "outside session"
    elif near_news(ctx, k):
        out["skip"] = "news"
    elif dist > P["stop_max"]:
        out["skip"] = "stop too wide"
    elif dist < P["stop_min"]:
        out["skip"] = "stop too tight"
    if out["skip"]:
        return out
    lv = levels_at(ctx, k)
    all_lv = [lv[x] for x in ("pdh", "pdl", "ppoc", "pvah", "pval", "cpoc", "cvah", "cval", "asia_h", "asia_l")
              if lv[x] is not None] + list(lv["phvn"])
    ahead = sorted((x - entry) * d for x in all_lv if (x - entry) * d >= P["tp_min_gap"])
    if not ahead:
        out["skip"] = "no target"
        return out
    if ahead[0] < dist:
        out["skip"] = "TP1 under 1R"
        return out
    out["tp1"] = entry + d * ahead[0]
    liq = [lv[x] for x in ("pdh", "pdl", "pvah", "pval", "cvah", "cval", "asia_h", "asia_l") if lv[x] is not None]
    nxt = sorted((x - entry) * d for x in liq if (x - entry) * d > ahead[0] + 1e-9)
    if nxt:
        out["tp2"] = entry + d * nxt[0]
    return out


def simulate(ctx: Ctx, d: int, pl: dict[str, Any]) -> dict[str, Any]:
    k, entry, stop, dist, tp1, tp2 = pl["k"], pl["entry"], pl["stop"], pl["dist"], pl["tp1"], pl["tp2"]
    uk = ctx.uk_close[k]
    hh, mm = P["flat"].split(":")
    deadline = uk.normalize() + pd.Timedelta(hours=int(hh), minutes=int(mm))
    f = P["tp1_frac"]
    r1, got1, exit_px, why, j = 0.0, False, entry, "flat_2150", k
    r2 = None
    for j in range(k + 1, len(ctx.c)):
        if ctx.uk_close[j] > deadline:
            j -= 1
            exit_px = float(ctx.c[j]) if j > k else entry
            break
        o, h, l, c = ctx.o[j], ctx.h[j], ctx.l[j], ctx.c[j]
        s = entry if got1 else stop
        if (o - s) * d <= 0:
            exit_px, why = float(o), "be_stop" if got1 else "stop"
            r2 = (o - entry) * d / dist
            break
        if (l <= s) if d == 1 else (h >= s):
            exit_px, why = s, "be_stop" if got1 else "stop"
            r2 = (s - entry) * d / dist
            break
        if not got1:
            if (h >= tp1) if d == 1 else (l <= tp1):
                got1, r1 = True, (tp1 - entry) * d / dist
        elif not np.isnan(tp2) and ((h >= tp2) if d == 1 else (l <= tp2)):
            exit_px, why = float(tp2), "tp2"
            r2 = (tp2 - entry) * d / dist
            break
        if ctx.uk_close[j] >= deadline:
            exit_px = float(c)
            break
    else:
        exit_px = float(ctx.c[j])
    if r2 is None:
        r2 = (exit_px - entry) * d / dist
    gross = f * r1 + (1 - f) * r2 if got1 else r2
    net = gross - P["cost_points"] / dist
    return dict(exit_i=j, exit_time=ctx.uk_close[j], exit=exit_px, exit_reason=why, tp1_hit=got1,
                gross_r=gross, net_r=net)


def signals(ctx: Ctx, returns: list[dict[str, Any]], kind: str) -> pd.DataFrame:
    """One row per qualified return that produced a trigger of `kind`, simulated on its own."""
    rows = []
    for ret in returns:
        d = ret["direction"]
        if not (ret["bias"] == d and ret["fvg"] and ret["profile"]):
            continue
        k = find_trigger(ctx, ret, kind)
        if k is None:
            continue
        pl = plan(ctx, ret, k)
        row = dict(zid=ret["zid"], r=ret["r"], direction="long" if d == 1 else "short",
                   zone_lo=round(ret["zone_lo"], 2), zone_hi=round(ret["zone_hi"], 2),
                   entry_time=ctx.uk_close[k], **{x: pl[x] for x in ("k", "entry", "stop", "dist", "tp1", "tp2", "session", "skip")})
        f = fp_reading(ctx, ret, k)
        row["fp_data"] = f is not None
        if f:
            row.update(f)
        if not pl["skip"]:
            row.update(simulate(ctx, d, pl))
        rows.append(row)
    return pd.DataFrame(rows)


def apply_day_rules(sig: pd.DataFrame) -> pd.DataFrame:
    """One position at a time, max trades per UK day, stop after consecutive losses."""
    if sig.empty:
        return sig
    t = sig[sig["skip"] == ""].sort_values("k")
    keep, busy_until, day, n_day, losses = [], -1, None, 0, 0
    for idx, row in t.iterrows():
        dday = row["entry_time"].date()
        if dday != day:
            day, n_day, losses = dday, 0, 0
        if row["k"] < busy_until or n_day >= P["max_trades_day"] or losses >= P["max_consec_losses"]:
            continue
        keep.append(idx)
        n_day += 1
        losses = losses + 1 if row["net_r"] < 0 else 0
        busy_until = row["exit_i"]
    return t.loc[keep]


# ---------------------------------------------------------------- statistics
def boot_ci(r: np.ndarray) -> tuple[float, float]:
    if len(r) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(P["seed"])
    m = rng.choice(r, size=(P["boot"], len(r)), replace=True).mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def stats(t: pd.DataFrame) -> dict[str, Any]:
    if t is None or t.empty or "net_r" not in t:
        return dict(n=0)
    r = t.sort_values("k")["net_r"].dropna().to_numpy(float)
    if len(r) == 0:
        return dict(n=0)
    g = t["gross_r"].dropna().to_numpy(float)
    eq = np.cumsum(r)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    streak = best = 0
    for x in r:
        streak = streak + 1 if x < 0 else 0
        best = max(best, streak)
    lo, hi = boot_ci(r)
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    return dict(n=len(r), win_rate=float((r > 0).mean()), avg_r_gross=float(g.mean()), exp_net=float(r.mean()),
                ci_lo=lo, ci_hi=hi, profit_factor=float(pos / neg) if neg > 0 else np.inf,
                max_dd_r=dd, max_losing_streak=best, total_r=float(r.sum()))
