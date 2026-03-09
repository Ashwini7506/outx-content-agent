"""
Utility: Logger.
Sets up Python logging for all agents.
Outputs to stdout + rotating file at logs/content_agent.log.
"""

import logging
import logging.handlers
import os
from pathlib import Path


_LOG_DIR  = Path(__file__).parent.parent / "logs"
_LOG_FILE = _LOG_DIR / "content_agent.log"

_configured = False


def setup_logging(level: int = logging.INFO) -> None:
    """Call once at startup (main.py). Safe to call multiple times."""
    global _configured
    if _configured:
        return

    _LOG_DIR.mkdir(exist_ok=True)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console = logging.StreamHandler()
    console.setFormatter(fmt)

    # Rotating file handler — 5 MB per file, keep 7 files
    file_handler = logging.handlers.RotatingFileHandler(
        _LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=7, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)

    root = logging.getLogger()
    root.setLevel(level)
    root.addHandler(console)
    root.addHandler(file_handler)

    _configured = True
    logging.getLogger(__name__).info("Logging initialised. Log file: %s", _LOG_FILE)


def get_logger(name: str) -> logging.Logger:
    """Convenience wrapper so agents don't need to import logging directly."""
    return logging.getLogger(name)
