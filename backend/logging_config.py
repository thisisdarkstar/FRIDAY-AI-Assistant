"""
FRIDAY AI - Comprehensive Logging & Diagnostics System
Provides structured console output, rotating file logs, and agent execution tracing.
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

MAIN_LOG_FILE = os.path.join(LOGS_DIR, "friday.log")
DEBUG_LOG_FILE = os.path.join(LOGS_DIR, "agent_debug.log")


def setup_friday_logging(log_level: int = logging.INFO):
    """Configure robust, multi-handler logging with file rotation."""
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
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_format)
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
    root_logger.addHandler(main_file_handler)

    # 3. Deep Debug File Handler (Captures all LLM payloads, tools, and stack traces)
    debug_file_handler = RotatingFileHandler(
        DEBUG_LOG_FILE,
        maxBytes=20 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )
    debug_file_handler.setLevel(logging.DEBUG)
    debug_format = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    debug_file_handler.setFormatter(debug_format)
    root_logger.addHandler(debug_file_handler)

    # Suppress verbose third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("watchfiles").setLevel(logging.WARNING)


# Initialize on import
setup_friday_logging()
