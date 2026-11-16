"""
FRIDAY AI - Comprehensive Logging & Diagnostics System
Provides structured console output, rotating file logs, agent execution tracing,
and automated credential/payload PII redaction.
"""

import os
import re
import sys
import logging
from logging.handlers import RotatingFileHandler

from backend.observability import request_id_filter

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

MAIN_LOG_FILE = os.path.join(LOGS_DIR, "friday.log")
DEBUG_LOG_FILE = os.path.join(LOGS_DIR, "agent_debug.log")

# Regex patterns for detecting credentials and sensitive tokens (Phase 5 Item 5.6)
_SENSITIVE_PATTERNS = [
    (re.compile(r'(?i)(api[-_]?key|authorization|bearer|token|secret|password)["\']?\s*[:=]\s*["\']?([^"\'\s,;]{6,})["\']?'), r'\1="[REDACTED]"'),
    (re.compile(r'(?i)\b(sk-[a-zA-Z0-9_\-]{16,})\b'), r'[REDACTED_API_KEY]'),
    (re.compile(r'(?i)\b(gsk_[a-zA-Z0-9_\-]{16,})\b'), r'[REDACTED_GROQ_KEY]'),
    (re.compile(r'(?i)\b(ghp_[a-zA-Z0-9]{20,})\b'), r'[REDACTED_GITHUB_KEY]'),
]


class SensitiveDataFilter(logging.Filter):
    """
    Redacts credentials, secrets, API tokens, and bounds runaway LLM prompt
    payload dumps in log records to prevent PII leakage.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            msg = record.msg
            for pattern, repl in _SENSITIVE_PATTERNS:
                msg = pattern.sub(repl, msg)
            if len(msg) > 6000 and any(k in msg.lower() for k in ("prompt", "system:", "messages:", "chat_completion", "payload")):
                msg = msg[:6000] + "... [PAYLOAD_TRUNCATED_AT_6K]"
            record.msg = msg
        return True


sensitive_data_filter = SensitiveDataFilter()


def setup_friday_logging(log_level: int = logging.INFO):
    """Configure robust, multi-handler logging with file rotation and credential redaction."""
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers if re-initialized
    if root_logger.handlers:
        for handler in list(root_logger.handlers):
            root_logger.removeHandler(handler)

    # 1. Console Formatter & Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_format = logging.Formatter(
        "%(asctime)s [%(levelname)s] [req=%(request_id)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_format)
    console_handler.addFilter(request_id_filter)
    console_handler.addFilter(sensitive_data_filter)
    root_logger.addHandler(console_handler)

    # 2. Main Rotating File Handler (10MB x 5 backups)
    main_file_handler = RotatingFileHandler(
        MAIN_LOG_FILE,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    main_file_handler.setLevel(logging.INFO)
    main_file_handler.setFormatter(console_format)
    main_file_handler.addFilter(request_id_filter)
    main_file_handler.addFilter(sensitive_data_filter)
    root_logger.addHandler(main_file_handler)

    # 3. Deep Debug File Handler (Captures detailed diagnostics with PII scrubbing)
    debug_file_handler = RotatingFileHandler(
        DEBUG_LOG_FILE,
        maxBytes=20 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )
    debug_file_handler.setLevel(logging.DEBUG)
    debug_format = logging.Formatter(
        "%(asctime)s [%(levelname)s] [req=%(request_id)s] %(name)s (%(filename)s:%(lineno)d): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    debug_file_handler.setFormatter(debug_format)
    debug_file_handler.addFilter(request_id_filter)
    debug_file_handler.addFilter(sensitive_data_filter)
    root_logger.addHandler(debug_file_handler)

    # Suppress verbose third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("watchfiles").setLevel(logging.WARNING)


# Initialize on import
setup_friday_logging()
