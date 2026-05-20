"""Shared utilities for logging, formatting, and trace output."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

LOG_DIR = Path(__file__).parent / "logs"


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure application logging to console and file."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("ai_os")
    if logger.handlers:
        return logger

    logger.setLevel(level)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(LOG_DIR / "ai_os.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError:
        logger.warning("File logging disabled (logs directory not writable)")

    return logger


def format_section(title: str, width: int = 50) -> str:
    """Return a formatted section header."""
    line = "=" * width
    return f"\n{line}\n{title}\n{line}"


def pretty_json(data: Any, indent: int = 2) -> str:
    """Serialize data to indented JSON."""
    return json.dumps(data, indent=indent, default=str)


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    """Clamp a float to [low, high]."""
    return max(low, min(high, value))
