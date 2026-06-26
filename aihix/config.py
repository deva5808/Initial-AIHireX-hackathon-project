"""Application configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    model_name: str = os.getenv("AIHIREX_MODEL_NAME", "BAAI/bge-small-en-v1.5")
    log_level: str = os.getenv("AIHIREX_LOG_LEVEL", "INFO")


settings = Settings()
