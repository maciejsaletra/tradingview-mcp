"""Settings: secrets from environment variables, everything else from config.toml."""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH: Path = Path(__file__).resolve().parent.parent / "config.toml"

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


class ConfigError(RuntimeError):
    """Raised at startup for missing/invalid configuration. Never contains values."""


@dataclass(frozen=True)
class RateLimitConfig:
    window_s: float = 60.0
    per_ip_max: int = 30
    global_max: int = 120


@dataclass(frozen=True)
class TelegramConfig:
    api_base: str = "https://api.telegram.org"
    timeout_s: float = 10.0
    max_attempts: int = 4
    backoff_base_s: float = 1.0
    backoff_cap_s: float = 30.0
    max_retry_after_s: float = 60.0
    open_message_cache: int = 1000


@dataclass(frozen=True)
class DedupeConfig:
    ttl_s: float = 604800.0
    sqlite_path: str | None = None


@dataclass(frozen=True)
class Settings:
    """Everything the app needs. Secret fields are excluded from repr()."""

    telegram_bot_token: str = field(repr=False)
    telegram_chat_id: int | str = field(repr=False)
    telegram_thread_id: int = field(repr=False)
    webhook_secret: str = field(repr=False)
    telegram_admin_chat_id: int | str | None = field(default=None, repr=False)
    paper_trade: bool = True
    display_symbol: str = "XAU"
    log_level: str = "INFO"
    max_body_bytes: int = 8192
    queue_max_size: int = 200
    shutdown_drain_s: float = 10.0
    client_ip_header: str | None = None
    rate_limit: RateLimitConfig = field(default_factory=RateLimitConfig)
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    dedupe: DedupeConfig = field(default_factory=DedupeConfig)

    def secret_values(self) -> tuple[str, ...]:
        """Strings that must never appear in logs or responses."""
        return (self.telegram_bot_token, self.webhook_secret)


def _section(data: Mapping[str, Any], name: str) -> Mapping[str, Any]:
    value = data.get(name, {})
    if not isinstance(value, Mapping):
        raise ConfigError(f"config.toml: [{name}] must be a table")
    return value


def _build(cls: type[Any], section: str, values: Mapping[str, Any]) -> Any:
    try:
        return cls(**values)
    except TypeError as exc:
        raise ConfigError(f"config.toml: unknown or invalid key in [{section}]") from exc


def _chat_id(raw: str) -> int | str:
    """Numeric chat ids become ints; '@channelusername' stays a string."""
    try:
        return int(raw)
    except ValueError:
        return raw


def _parse_bool(name: str, raw: str) -> bool:
    lowered = raw.strip().lower()
    if lowered in _TRUE:
        return True
    if lowered in _FALSE:
        return False
    raise ConfigError(f"Environment variable {name} must be true or false")


def load_file_config(path: Path | None = None) -> dict[str, Any]:
    target = path or DEFAULT_CONFIG_PATH
    try:
        with target.open("rb") as handle:
            return tomllib.load(handle)
    except FileNotFoundError as exc:
        raise ConfigError(f"Config file not found: {target}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Config file is not valid TOML: {target}") from exc


def load_settings(
    env: Mapping[str, str] | None = None,
    config_path: Path | None = None,
) -> Settings:
    """Build Settings from the environment and config.toml.

    Raises ConfigError naming every missing required variable (names only).
    """
    environ: Mapping[str, str] = os.environ if env is None else env

    def get(name: str) -> str | None:
        value = environ.get(name)
        if value is None or not value.strip():
            return None
        return value.strip()

    token = get("TELEGRAM_BOT_TOKEN")
    chat_id = get("TELEGRAM_CHAT_ID")
    thread_var = "TELEGRAM_THREAD_ID"
    thread_raw = get(thread_var)
    if thread_raw is None:
        thread_raw = get("TELEGRAM_THREAD_XAU")
        if thread_raw is not None:
            thread_var = "TELEGRAM_THREAD_XAU"
    secret = get("WEBHOOK_SECRET")

    missing: list[str] = []
    if token is None:
        missing.append("TELEGRAM_BOT_TOKEN")
    if chat_id is None:
        missing.append("TELEGRAM_CHAT_ID")
    if thread_raw is None:
        missing.append("TELEGRAM_THREAD_ID (or TELEGRAM_THREAD_XAU)")
    if secret is None:
        missing.append("WEBHOOK_SECRET")
    if token is None or chat_id is None or thread_raw is None or secret is None:
        raise ConfigError("Missing required environment variables: " + ", ".join(missing))

    try:
        thread_id = int(thread_raw)
    except ValueError:
        raise ConfigError(f"Environment variable {thread_var} must be an integer") from None

    if config_path is None:
        override = get("RELAY_CONFIG")
        config_path = Path(override) if override else None
    data = load_file_config(config_path)

    relay = dict(_section(data, "relay"))
    paper_default = relay.pop("paper_trade", True)
    if not isinstance(paper_default, bool):
        raise ConfigError("config.toml: relay.paper_trade must be true or false")
    paper_raw = get("PAPER_TRADE")
    paper = paper_default if paper_raw is None else _parse_bool("PAPER_TRADE", paper_raw)

    admin_raw = get("TELEGRAM_ADMIN_CHAT_ID")
    relay["client_ip_header"] = relay.get("client_ip_header") or None
    dedupe = dict(_section(data, "dedupe"))
    dedupe["sqlite_path"] = dedupe.get("sqlite_path") or None

    try:
        return Settings(
            telegram_bot_token=token,
            telegram_chat_id=_chat_id(chat_id),
            telegram_thread_id=thread_id,
            webhook_secret=secret,
            telegram_admin_chat_id=None if admin_raw is None else _chat_id(admin_raw),
            paper_trade=paper,
            rate_limit=_build(RateLimitConfig, "rate_limit", _section(data, "rate_limit")),
            telegram=_build(TelegramConfig, "telegram", _section(data, "telegram")),
            dedupe=_build(DedupeConfig, "dedupe", dedupe),
            **relay,
        )
    except TypeError as exc:
        raise ConfigError("config.toml: unknown or invalid key in [relay]") from exc
