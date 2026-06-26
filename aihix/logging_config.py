"""Logging helpers for AIHireX."""

from __future__ import annotations

import logging

from aihix.config import settings


def configure_logging() -> None:
    """Configure application-wide logging once."""

    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
