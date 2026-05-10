"""Shared logging helpers for FRIDAY.

The assistant has several runtime surfaces (CLI, voice loop, Flask, browser UI),
so plain module loggers are hard to stitch together after something goes wrong.
This module keeps setup lightweight while adding:

- rotating log files
- request IDs carried through the current thread/context
- consistent formatting across runtime entry points
"""

from __future__ import annotations

from contextlib import contextmanager
import contextvars
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import re
import sys
from typing import Iterator
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = PROJECT_ROOT / "backend" / "logs"

DEFAULT_FORMAT = (
    "%(asctime)s - %(levelname)s - [%(request_id)s] - "
    "%(name)s:%(lineno)d - %(message)s"
)

_REQUEST_ID: contextvars.ContextVar[str] = contextvars.ContextVar(
    "friday_request_id",
    default="-",
)
_FACTORY_INSTALLED = False


def get_request_id() -> str:
    return _REQUEST_ID.get()


def new_request_id(prefix: str = "req") -> str:
    return f"{prefix}-{uuid4().hex[:10]}"


def set_request_id(request_id: str | None = None):
    return _REQUEST_ID.set(request_id or new_request_id())


def reset_request_id(token) -> None:
    if token is not None:
        _REQUEST_ID.reset(token)


@contextmanager
def request_context(prefix: str = "req", request_id: str | None = None) -> Iterator[str]:
    rid = request_id or new_request_id(prefix)
    token = set_request_id(rid)
    try:
        yield rid
    finally:
        reset_request_id(token)


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _level_from_env(default: str = "INFO") -> int:
    raw = os.getenv("FRIDAY_LOG_LEVEL", default).strip().upper()
    return getattr(logging, raw, logging.INFO)


def _install_record_factory() -> None:
    global _FACTORY_INSTALLED
    if _FACTORY_INSTALLED:
        return

    previous_factory = logging.getLogRecordFactory()

    def record_factory(*args, **kwargs):
        record = previous_factory(*args, **kwargs)
        if not hasattr(record, "request_id"):
            record.request_id = get_request_id()
        return record

    logging.setLogRecordFactory(record_factory)
    _FACTORY_INSTALLED = True


def _make_rotating_handler(log_file: str | Path, level: int) -> RotatingFileHandler:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = Path(log_file)
    if not path.is_absolute():
        path = LOG_DIR / path

    max_bytes = int(os.getenv("FRIDAY_LOG_MAX_BYTES", str(5 * 1024 * 1024)))
    backup_count = int(os.getenv("FRIDAY_LOG_BACKUP_COUNT", "5"))

    handler = RotatingFileHandler(
        path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    # Rename rotated files from  friday.log.1 → friday.1.log  so the
    # .log extension is preserved and editors/tools recognise them correctly.
    handler.namer = lambda name: re.sub(r'\.log\.(\d+)$', r'.\1.log', name)
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(DEFAULT_FORMAT))
    handler._friday_log_path = str(path.resolve())  # type: ignore[attr-defined]
    return handler


def _handler_exists(logger: logging.Logger, log_file: str | Path) -> bool:
    path = Path(log_file)
    if not path.is_absolute():
        path = LOG_DIR / path
    resolved = str(path.resolve())
    return any(getattr(handler, "_friday_log_path", None) == resolved for handler in logger.handlers)


def configure_logging(
    *,
    log_file: str = "friday.log",
    level: int | None = None,
    force: bool = False,
    console: bool | None = None,
) -> Path:
    """Configure the root logger once and return the active log path."""
    _install_record_factory()
    log_level = level if level is not None else _level_from_env()
    root = logging.getLogger()
    root.setLevel(log_level)

    if force:
        for handler in list(root.handlers):
            root.removeHandler(handler)
            try:
                handler.close()
            except Exception:
                pass

    if not _handler_exists(root, log_file):
        root.addHandler(_make_rotating_handler(log_file, log_level))

    if console is None:
        console = _env_flag("FRIDAY_LOG_CONSOLE", default=False)
    if console and not any(getattr(handler, "_friday_console", False) for handler in root.handlers):
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(logging.Formatter(DEFAULT_FORMAT))
        console_handler._friday_console = True  # type: ignore[attr-defined]
        root.addHandler(console_handler)

    for noisy_name in (
        "litellm",
        "openai",
        "httpx",
        "httpcore",
        "urllib3",
        "faster_whisper",
        "sounddevice",
        "comtypes",
        "pycaw",
        "werkzeug",
    ):
        logging.getLogger(noisy_name).setLevel(logging.WARNING)

    active_path = Path(log_file)
    if not active_path.is_absolute():
        active_path = LOG_DIR / active_path
    logging.getLogger(__name__).debug("Logging configured at %s", active_path)
    return active_path


def configure_named_logger(
    logger_name: str,
    *,
    log_file: str,
    level: int | None = None,
    propagate: bool = True,
) -> logging.Logger:
    """Attach a rotating file handler to a named logger without hijacking root."""
    _install_record_factory()
    log_level = level if level is not None else _level_from_env()
    logger = logging.getLogger(logger_name)
    logger.setLevel(log_level)
    logger.propagate = propagate

    if not _handler_exists(logger, log_file):
        logger.addHandler(_make_rotating_handler(log_file, log_level))

    return logger
