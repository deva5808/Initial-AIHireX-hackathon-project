"""Candidate ranking utilities."""

from __future__ import annotations

from typing import Any


class CandidateRanker:
    """Rank candidates by final and semantic scores."""

    def rank_candidates(self, candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Sort candidates and assign one-based ranks."""

        sorted_candidates = sorted(
            candidates,
            key=lambda item: (item.get("final_score", 0), item.get("semantic_score", 0)),
            reverse=True,
        )
        for index, candidate in enumerate(sorted_candidates, start=1):
            candidate["rank"] = index
        return sorted_candidates
