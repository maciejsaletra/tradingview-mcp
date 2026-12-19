"""Telegram HTML message rendering. Every user-supplied field is HTML-escaped."""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape

from .schema import Alert, ZoneEvent

FOOTER = "<i>Not financial advice. Trading involves risk of loss.</i>"

_PATTERN_NAMES: dict[str, str] = {
    "ascending_triangle": "Ascending triangle",
    "descending_triangle": "Descending triangle",
    "symmetrical_triangle": "Symmetrical triangle",
    "rising_wedge": "Rising wedge",
    "falling_wedge": "Falling wedge",
    "bull_flag": "Bull flag",
    "bear_flag": "Bear flag",
    "bull_pennant": "Bull pennant",
    "bear_pennant": "Bear pennant",
}

_UPDATE_TEXT: dict[str, str] = {
    "tp1": "TP1 HIT (50% closed, stop to breakeven)",
    "tp2": "TP2 HIT (trade closed)",
    "sl": "STOPPED OUT",
    "timeout": "TIME STOP (closed at market)",
}


def fmt_num(value: float, max_decimals: int = 5) -> str:
    """Trim trailing zeros but keep at least one decimal: 2361 -> '2361.0'."""
    text = f"{value:.{max_decimals}f}".rstrip("0")
    return text + "0" if text.endswith(".") else text


def fmt_score(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else fmt_num(value, 2)


def fmt_tf(tf: str) -> str:
    """TradingView sends minutes ('60') or 'D'/'W'/'M'; show '1h', '15m', '1D'."""
    if tf.isdigit():
        minutes = int(tf)
        if minutes >= 60 and minutes % 60 == 0:
            return f"{minutes // 60}h"
        return f"{minutes}m"
    if tf in {"D", "W", "M"}:
        return f"1{tf}"
    return tf


def risk_reward(entry: float, sl: float, tp: float) -> float:
    """R:R = |tp - entry| / |entry - sl|."""
    return abs(tp - entry) / abs(entry - sl)


def fmt_time(when: datetime) -> str:
    return when.astimezone(UTC).strftime("%Y-%m-%d %H:%M")


def _head(alert: Alert, display_symbol: str, paper: bool, tail: str) -> str:
    prefix = "[PAPER] " if paper else ""
    parts = " | ".join(
        [escape(display_symbol), escape(fmt_tf(alert.tf)), alert.side.upper(), tail]
    )
    return f"<b>{prefix}{parts}</b>"


def _time_id_line(alert: Alert, received_at: datetime) -> str:
    return f"Time (UTC): {fmt_time(received_at)} | ID: <code>{escape(alert.id)}</code>"


def format_open(alert: Alert, display_symbol: str, paper: bool, received_at: datetime) -> str:
    pattern = _PATTERN_NAMES[alert.pattern]
    rr1 = fmt_num(risk_reward(alert.entry, alert.sl, alert.tp1), 2)
    rr2 = fmt_num(risk_reward(alert.entry, alert.sl, alert.tp2), 2)
    lines = [
        _head(alert, display_symbol, paper, f"{pattern} breakout"),
        (
            f"Entry {fmt_num(alert.entry)} | SL {fmt_num(alert.sl)} | "
            f"TP1 {fmt_num(alert.tp1)} | TP2 {fmt_num(alert.tp2)}"
        ),
        f"R:R 1:{rr1} / 1:{rr2} | Score {fmt_score(alert.score)}/100",
        f"Symbol: {escape(alert.symbol)}",
        _time_id_line(alert, received_at),
    ]
    if alert.of_flag is not None:
        flag = "yes" if alert.of_flag else "no"
        lines.append(f"Order-flow flag: {flag} (forward-test only)")
    lines.append(FOOTER)
    return "\n".join(lines)


def format_update(alert: Alert, display_symbol: str, paper: bool, received_at: datetime) -> str:
    pattern = _PATTERN_NAMES[alert.pattern]
    lines = [_head(alert, display_symbol, paper, f"{pattern} - {_UPDATE_TEXT[alert.event]}")]
    if alert.price is not None:
        lines.append(f"Price {fmt_num(alert.price)}")
    lines.append(f"Symbol: {escape(alert.symbol)}")
    lines.append(_time_id_line(alert, received_at))
    lines.append(FOOTER)
    return "\n".join(lines)


def _opt(value: float | None, decimals: int = 2) -> str:
    return "-" if value is None else fmt_num(value, decimals)


def format_zone_event(ev: ZoneEvent, display_symbol: str, paper: bool, received_at: datetime) -> str:
    """Paper-log message for a confluence-zone return or its simulated outcome."""
    prefix = "[PAPER] " if paper else ""
    head = f"{escape(display_symbol)} | {escape(fmt_tf(ev.tf))} | {ev.side.upper()}"
    tail = f"Time (UTC): {fmt_time(received_at)} | ID: <code>{escape(ev.id)}</code>"
    if ev.event == "result":
        r = ev.r_net if ev.r_net is not None else 0.0
        lines = [
            f"<b>{prefix}{head} | zone log RESULT {r:+.2f}R after costs</b>",
            f"Exit {_opt(ev.exit)} | {escape(ev.reason or '-')}",
            tail,
            "<i>Simulated outcome for research logging. Not a trade signal.</i>",
        ]
        return "\n".join(lines)
    lines = [
        f"<b>{prefix}{head} | zone return {escape(ev.variant or '-')} [{escape(ev.sources or '-')}]</b>",
        f"Zone {_opt(ev.zone_lo)} - {_opt(ev.zone_hi)} | window {escape(ev.window or '-')}",
        f"Levels: {escape(ev.levels or '-')}",
        f"Hyp. entry {_opt(ev.entry)} | SL {_opt(ev.sl)} | TP1 {_opt(ev.tp1)} | TP2 {_opt(ev.tp2)}",
        f"Status: {escape(ev.status or '-')} | price trigger: {escape(ev.trigger or '-')}",
    ]
    if ev.fp_delta is None:
        lines.append("Footprint: no data")
    else:
        verdict = "-" if ev.fp_pass is None else ("pass" if ev.fp_pass else "fail")
        lines.append(
            f"Footprint: delta {_opt(ev.fp_delta, 0)} ({_opt(ev.fp_ratio)}) | imb with/against "
            f"{_opt(ev.fp_with, 0)}/{_opt(ev.fp_against, 0)} | opp stack {_opt(ev.fp_opp_stack, 0)} | "
            f"vol x{_opt(ev.fp_vol)} | POC {escape(ev.fp_poc or '-')} | abs {escape(ev.fp_abs or '-')} | rule {verdict}"
        )
    lines += [tail, "<i>Research logging only. Not a trade signal. Not financial advice.</i>"]
    return "\n".join(lines)


def format_alert(
    alert: Alert | ZoneEvent, display_symbol: str, paper: bool, received_at: datetime
) -> str:
    if isinstance(alert, ZoneEvent):
        return format_zone_event(alert, display_symbol, paper, received_at)
    if alert.event == "open":
        return format_open(alert, display_symbol, paper, received_at)
    return format_update(alert, display_symbol, paper, received_at)


def format_test_message(display_symbol: str, paper: bool, now: datetime) -> str:
    mode = "paper" if paper else "live"
    return "\n".join(
        [
            "<b>TEST MESSAGE - not a signal</b>",
            f"Relay delivery check for {escape(display_symbol)} ({mode} mode).",
            f"Time (UTC): {fmt_time(now)}",
        ]
    )


def format_admin_notice(alert_id: str, event: str, attempts: int, detail: str) -> str:
    return "\n".join(
        [
            "<b>Relay: Telegram delivery FAILED</b>",
            f"ID: <code>{escape(alert_id)}</code> | event: {escape(event)}",
            f"Attempts: {attempts} | {escape(detail)}",
        ]
    )
