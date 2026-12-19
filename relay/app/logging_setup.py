"""Structured JSON-lines logging with secret redaction.

All relay modules log through the single ``relay`` logger:

    log.info("webhook_accepted", extra={"fields": {"id": ..., "event": ...}})

Redaction happens twice: a logger-level filter rewrites records at the source
(so any handler, including pytest's caplog, only ever sees redacted text) and
the JSON formatter redacts the final line again. httpx/httpcore log request
URLs - which contain the bot token - so they are silenced below WARNING and
get the same filter.
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from typing import Any

LOGGER_NAME = "relay"
REDACTED = "[REDACTED]"
_URL_LOGGERS = ("httpx", "httpcore")
_HANDLER_NAME = "relay-json"


def get_logger() -> logging.Logger:
    return logging.getLogger(LOGGER_NAME)


def redact(text: str, secrets: Iterable[str]) -> str:
    """Replace every occurrence of every secret in ``text``."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, REDACTED)
    return text


def _redact_value(value: Any, secrets: tuple[str, ...]) -> Any:
    if isinstance(value, str):
        return redact(value, secrets)
    if isinstance(value, Mapping):
        return {str(k): _redact_value(v, secrets) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_redact_value(v, secrets) for v in value]
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return redact(str(value), secrets)


class RedactingFilter(logging.Filter):
    """Rewrites a record in place so no secret survives in msg, args or fields."""

    def __init__(self, secrets: Iterable[str]) -> None:
        super().__init__()
        self._secrets: tuple[str, ...] = tuple(s for s in secrets if s)

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact(record.getMessage(), self._secrets)
        record.args = None
        fields = getattr(record, "fields", None)
        if fields is not None:
            record.fields = _redact_value(fields, self._secrets)
        if record.exc_info:
            # Tracebacks of HTTP errors carry request URLs; keep only the type name.
            exc_type = record.exc_info[0]
            record.msg += f" [{exc_type.__name__ if exc_type else 'exception'}]"
            record.exc_info = None
            record.exc_text = None
        return True


class JsonFormatter(logging.Formatter):
    """One JSON object per line: ts, level, logger, msg, plus ``fields``."""

    def __init__(self, secrets: Iterable[str] = ()) -> None:
        super().__init__()
        self._secrets: tuple[str, ...] = tuple(s for s in secrets if s)

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        fields = getattr(record, "fields", None)
        if isinstance(fields, Mapping):
            for key, value in fields.items():
                payload.setdefault(str(key), value)
        return redact(json.dumps(payload, default=str, ensure_ascii=False), self._secrets)


def configure_logging(level: str, secrets: Iterable[str]) -> logging.Logger:
    """Idempotently install the JSON handler and redaction for these secrets."""
    secret_tuple = tuple(s for s in secrets if s)
    logger = get_logger()
    logger.setLevel(level.upper())

    for handler in list(logger.handlers):
        if handler.get_name() == _HANDLER_NAME:
            logger.removeHandler(handler)
    handler = logging.StreamHandler(sys.stderr)
    handler.set_name(_HANDLER_NAME)
    handler.setFormatter(JsonFormatter(secret_tuple))
    logger.addHandler(handler)

    for name in (LOGGER_NAME, *_URL_LOGGERS):
        target = logging.getLogger(name)
        for existing in list(target.filters):
            if isinstance(existing, RedactingFilter):
                target.removeFilter(existing)
        target.addFilter(RedactingFilter(secret_tuple))
    for name in _URL_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
    return logger
