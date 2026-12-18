"""Breakout features and toggleable filters.

Features are computed once per breakout candidate from data up to the breakout bar's
close. Filters are boolean masks over those features, so every filter combination can be
evaluated without re-running detection.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from . import indicators as ind
from .data import htf_trend, normalize_tf
from .patterns import FLAG_KINDS

FILTERS = ("volume", "chop", "cvd_proxy", "htf", "session", "news", "vp")
CORE = ("volume", "chop", "htf")  # session and news exist as toggles but are OFF in this round
# filter sets that are evaluated (kept small on purpose: every set is a statistical trial)
COMBOS: dict[str, tuple[str, ...]] = {
    "none": (),
    **{f"only_{f}": (f,) for f in FILTERS},
    "core": CORE,
    "core+cvd_proxy": CORE + ("cvd_proxy",),
    "core+vp": CORE + ("vp",),
    "all": FILTERS,
}


def load_news(path: str | None) -> np.ndarray:
    """Event times (UTC, ns) from a CSV with a datetime_utc column. Empty array if no file."""
    if not path:
        return np.array([], dtype="datetime64[ns]")
    ev = pd.read_csv(path)
    return np.sort(pd.to_datetime(ev["datetime_utc"], utc=True).dt.tz_localize(None).to_numpy().astype("datetime64[ns]"))


def session_mask(close_time: pd.DatetimeIndex, sessions: dict[str, list[str]]) -> np.ndarray:
    """True where the bar CLOSE (= entry time) falls inside any configured session."""
    ok = np.zeros(len(close_time), dtype=bool)
    for tz, start, end in sessions.values():
        local = close_time.tz_convert(tz)
        minutes = local.hour * 60 + local.minute
        s, e = (int(x[:2]) * 60 + int(x[3:]) for x in (start, end))
        ok |= (minutes >= s) & (minutes <= e) & (local.dayofweek < 5)
    return ok


def news_mask(open_time: pd.DatetimeIndex, bar: pd.Timedelta, events: np.ndarray, window_min: int) -> np.ndarray:
    """True where the bar interval overlaps [event - window, event + window]."""
    if len(events) == 0:
        return np.zeros(len(open_time), dtype=bool)
    w = np.timedelta64(window_min, "m")
    t0 = open_time.tz_localize(None).to_numpy().astype("datetime64[ns]")
    t1 = t0 + bar.to_timedelta64()
    # first event with event + w > bar open; blocked if that event - w < bar close
    j = np.searchsorted(events + w, t0, side="right")
    j_ok = j < len(events)
    blocked = np.zeros(len(t0), dtype=bool)
    blocked[j_ok] = events[j[j_ok]] - w < t1[j_ok]
    return blocked


def add_features(cands: pd.DataFrame, df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray) -> pd.DataFrame:
    """Attach filter features to breakout candidates (one row per breakout)."""
    f = cfg["filters"]
    tf = normalize_tf(tf)
    bar = pd.Timedelta(tf)
    vol = df["volume"].to_numpy()
    close = df["close"].to_numpy()
    high, low = df["high"].to_numpy(), df["low"].to_numpy()
    vol_sma = ind.sma(df["volume"], f["vol_sma_len"]).to_numpy()
    chop = ind.choppiness(df, f["chop_len"]).to_numpy()
    cvd = ind.cvd_proxy(df).to_numpy()
    trend = htf_trend(df, tf, f["htf_map"][tf], f["htf_ema_len"])
    in_session = session_mask(df.index + bar, cfg["sessions"])
    in_news = news_mask(df.index, bar, events, f["news_window_min"])
    roll = df["roll"].to_numpy()

    rows: list[dict[str, Any]] = []
    for r in cands.itertuples():
        t, s = r.bar, r.start
        pat_vol = vol[s:t]  # pattern bars, breakout bar excluded
        slope = float(np.polyfit(np.arange(len(pat_vol)), pat_vol, 1)[0]) if len(pat_vol) >= 3 else np.nan
        k = max(t - f["cvd_lookback"], 0)
        rows.append({
            "time": df.index[t] + bar,  # entry time = close of the breakout bar
            "vol_ratio": vol[t] / vol_sma[t] if vol_sma[t] > 0 else np.nan,
            "vol_slope": slope,
            "pat_bars": t - s,
            "chop_mean": float(np.nanmean(chop[s:t])) if np.isfinite(chop[s:t]).any() else np.nan,
            "chop_falling": bool(chop[t] < chop[t - 1]),
            "cvd_proxy_delta": float(cvd[t] - cvd[k]),
            "htf_trend": int(trend[t]),
            "in_session": bool(in_session[t]),
            "news_block": bool(in_news[t]),
            "vp_block": ind.volume_profile_block(
                high, low, vol, max(t - f["vp_lookback"], 0), t, r.entry, r.side, r.atr,
                f["vp_bin_atr"], f["vp_zone_atr"], f["vp_hvn_mult"]),
            "roll_in_pattern": bool(roll[s:t + 1].any()),
            # move INTO the pattern, in ATR: sign vs trade side says continuation or reversal
            "prior_move_atr": float((close[s] - close[max(s - f.get("prior_lookback", 30), 0)]) / r.atr),
        })
    return pd.concat([cands.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def filter_masks(c: pd.DataFrame, cfg: dict[str, Any]) -> dict[str, np.ndarray]:
    """One boolean pass-mask per filter."""
    f = cfg["filters"]
    is_flag = c["pattern"].isin(FLAG_KINDS).to_numpy()
    min_bars = np.where(is_flag, cfg["flag"]["min_bars"], f["vol_decline_min_bars"])
    side = c["side"].to_numpy()
    spike = (c["vol_ratio"] > f["vol_mult"]).to_numpy()
    decline = ((c["vol_slope"] < 0) & (c["pat_bars"] >= min_bars)).to_numpy()
    chop_high = (c["chop_mean"] > f["chop_min"]).to_numpy()
    chop_falling = c["chop_falling"].to_numpy(dtype=bool)
    return {
        "vol_spike": spike, "vol_decline": decline, "volume": spike & decline,
        "chop_high": chop_high, "chop_falling": chop_falling, "chop": chop_high & chop_falling,
        "cvd_proxy": (np.sign(c["cvd_proxy_delta"].to_numpy()) == side),
        "htf": (c["htf_trend"].to_numpy() == side),
        "session": c["in_session"].to_numpy(),
        "news": ~c["news_block"].to_numpy(),
        "vp": ~c["vp_block"].to_numpy(),
    }


def role(c: pd.DataFrame, min_move_atr: float = 1.0) -> np.ndarray:
    """continuation / reversal / neutral: trade side vs the move that led into the pattern.

    Flags and pennants are continuation by construction (they require a pole).
    """
    signed = c["prior_move_atr"].to_numpy() * c["side"].to_numpy()
    out = np.where(signed >= min_move_atr, "continuation", np.where(signed <= -min_move_atr, "reversal", "neutral"))
    return np.where(c["pattern"].isin(FLAG_KINDS).to_numpy(), "continuation", out)


def combo_mask(masks: dict[str, np.ndarray], combo: str) -> np.ndarray:
    n = len(next(iter(masks.values())))
    m = np.ones(n, dtype=bool)
    for name in COMBOS[combo]:
        m &= masks[name]
    return m


def score(c: pd.DataFrame, masks: dict[str, np.ndarray]) -> np.ndarray:
    """0-100: pattern quality (50) + filter agreement (50). Mirrored in the Pine scripts."""
    quality = (
        20.0 * np.clip((c["n_pivots"].to_numpy() - 4) / 2.0, 0, 1)
        + 15.0 * (1.0 - np.clip(c["resid_atr"].to_numpy() / 0.3, 0, 1))
        + 15.0 * np.clip((1.0 - c["conv"].to_numpy()) / 0.6, 0, 1)
    )
    agree = sum(masks[k].astype(float) for k in ("volume", "chop", "cvd_proxy", "htf", "session"))
    return np.round(quality + 10.0 * agree).astype(int)
