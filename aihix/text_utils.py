"""Shared text normalization and extraction helpers."""

from __future__ import annotations

import re
from collections import Counter
from typing import Iterable


SKILL_VOCABULARY = {
    "python",
    "java",
    "javascript",
    "typescript",
    "c++",
    "c#",
    "sql",
    "nosql",
    "aws",
    "azure",
    "gcp",
    "docker",
    "kubernetes",
    "linux",
    "git",
    "fastapi",
    "flask",
    "django",
    "streamlit",
    "react",
    "node.js",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "nlp",
    "machine learning",
    "deep learning",
    "computer vision",
    "data analysis",
    "data engineering",
    "spark",
    "hadoop",
    "airflow",
    "mlops",
    "langchain",
    "llm",
    "rag",
    "faiss",
    "openai",
    "rest api",
    "microservices",
    "ci/cd",
    "terraform",
    "mongodb",
    "postgresql",
    "mysql",
    "redis",
    "excel",
    "power bi",
    "tableau",
}


def clean_text(text: str) -> str:
    """Normalize whitespace while preserving useful punctuation."""

    return re.sub(r"\s+", " ", text or "").strip()


def split_lines(text: str) -> list[str]:
    """Return non-empty stripped lines."""

    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def extract_skills(text: str, vocabulary: Iterable[str] | None = None) -> list[str]:
    """Extract known skills from text using robust boundary matching."""

    normalized = f" {clean_text(text).lower()} "
    skills = []
    for skill in sorted(vocabulary or SKILL_VOCABULARY, key=len, reverse=True):
        escaped = re.escape(skill.lower())
        pattern = rf"(?<![a-z0-9+#.]){escaped}(?![a-z0-9+#.])"
        if re.search(pattern, normalized):
            skills.append(skill)
    return sorted(set(skills))


def count_repeated_items(items: Iterable[str]) -> dict[str, int]:
    """Count repeated normalized items."""

    counter = Counter(item.strip().lower() for item in items if item and item.strip())
    return {item: count for item, count in counter.items() if count > 1}


def clamp_score(value: float) -> float:
    """Clamp a numeric value to the 0-100 scoring range."""

    return round(max(0.0, min(100.0, value)), 2)
