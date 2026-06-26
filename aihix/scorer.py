"""Candidate scoring logic."""

from __future__ import annotations

import re
from typing import Any

from aihix.text_utils import clamp_score


class CandidateScorer:
    """Score candidates using weighted explainable criteria."""

    WEIGHTS = {
        "skill_score": 0.45,
        "experience_score": 0.25,
        "project_score": 0.15,
        "certification_score": 0.10,
        "education_score": 0.05,
    }

    def score(self, candidate_data: dict[str, Any], jd_data: dict[str, Any], semantic_score: float) -> dict[str, float]:
        """Return weighted score details for a candidate."""

        skill_score = self._skill_score(candidate_data, jd_data, semantic_score)
        experience_score = self._experience_score(candidate_data, jd_data)
        project_score = self._presence_score(candidate_data.get("projects"), semantic_score, default=45)
        certification_score = self._presence_score(candidate_data.get("certifications"), semantic_score, default=50)
        education_score = self._education_score(candidate_data, jd_data)

        scores = {
            "skill_score": skill_score,
            "experience_score": experience_score,
            "project_score": project_score,
            "certification_score": certification_score,
            "education_score": education_score,
        }
        final_score = sum(scores[key] * weight for key, weight in self.WEIGHTS.items())
        scores["semantic_score"] = clamp_score(semantic_score)
        scores["final_score"] = clamp_score(final_score)
        return scores

    def _skill_score(self, candidate_data: dict[str, Any], jd_data: dict[str, Any], semantic_score: float) -> float:
        required = set(jd_data.get("mandatory_skills") or [])
        preferred = set(jd_data.get("preferred_skills") or [])
        candidate = set(candidate_data.get("skills") or [])
        if not required and not preferred:
            return clamp_score(semantic_score)

        required_score = (len(required & candidate) / len(required) * 75) if required else 55
        preferred_score = (len(preferred & candidate) / len(preferred) * 25) if preferred else 15
        blended = required_score + preferred_score
        return clamp_score((blended * 0.75) + (semantic_score * 0.25))

    def _experience_score(self, candidate_data: dict[str, Any], jd_data: dict[str, Any]) -> float:
        required_years = self._extract_years(jd_data.get("experience", ""))
        candidate_years = self._extract_years(" ".join(candidate_data.get("experience") or []))
        if required_years <= 0:
            return 70.0 if candidate_years > 0 else 45.0
        if candidate_years <= 0:
            return 20.0
        return clamp_score((candidate_years / required_years) * 100)

    def _education_score(self, candidate_data: dict[str, Any], jd_data: dict[str, Any]) -> float:
        required = (jd_data.get("education") or "").lower()
        education = " ".join(candidate_data.get("education") or []).lower()
        if not required:
            return 75.0 if education else 45.0
        required_terms = {term for term in re.findall(r"[a-zA-Z.]+", required) if len(term) > 2}
        if not required_terms:
            return 60.0
        hits = sum(1 for term in required_terms if term in education)
        return clamp_score((hits / len(required_terms)) * 100)

    def _presence_score(self, values: Any, semantic_score: float, default: float) -> float:
        if not values:
            return default
        count = len(values) if isinstance(values, list) else 1
        return clamp_score(min(100, 55 + count * 12 + semantic_score * 0.1))

    def _extract_years(self, text: str) -> float:
        matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", text or "", flags=re.IGNORECASE)
        return max((float(match) for match in matches), default=0.0)
