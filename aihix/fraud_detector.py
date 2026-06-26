"""Suspicious candidate profile detection."""

from __future__ import annotations

import re
from typing import Any

from aihix.text_utils import count_repeated_items


class FraudDetector:
    """Detect suspicious or incomplete resume signals."""

    CRITICAL_FIELDS = ("email", "phone", "skills", "experience")

    def analyze(self, candidate_data: dict[str, Any]) -> dict[str, Any]:
        """Return a risk score and concrete flags."""

        flags: list[str] = []
        raw_text = candidate_data.get("raw_text", "")

        age = self._extract_age(raw_text)
        years = self._extract_total_experience(candidate_data)
        if age and years and years > max(age - 16, 0):
            flags.append("Experience exceeds plausible working age.")

        repeated_skills = count_repeated_items(candidate_data.get("skills") or [])
        if any(count >= 3 for count in repeated_skills.values()):
            flags.append("Too many repeated skills.")

        if self._has_unrealistic_timeline(raw_text):
            flags.append("Unrealistic timeline detected.")

        missing = [field for field in self.CRITICAL_FIELDS if not candidate_data.get(field)]
        if missing:
            flags.append(f"Missing critical fields: {', '.join(missing)}.")

        duplicate_certs = count_repeated_items(candidate_data.get("certifications") or [])
        if duplicate_certs:
            flags.append("Duplicate certifications detected.")

        risk_score = min(100, len(flags) * 20)
        return {"risk_score": risk_score, "flags": flags}

    def _extract_age(self, text: str) -> int | None:
        match = re.search(r"\bage\s*[:\-]?\s*(\d{2})\b", text or "", flags=re.IGNORECASE)
        return int(match.group(1)) if match else None

    def _extract_total_experience(self, candidate_data: dict[str, Any]) -> float:
        text = " ".join(candidate_data.get("experience") or [])
        matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", text, flags=re.IGNORECASE)
        return max((float(value) for value in matches), default=0.0)

    def _has_unrealistic_timeline(self, text: str) -> bool:
        years = [int(year) for year in re.findall(r"\b(19\d{2}|20\d{2})\b", text or "")]
        if len(years) < 2:
            return False
        return min(years) > max(years) or any(year > 2100 for year in years)
