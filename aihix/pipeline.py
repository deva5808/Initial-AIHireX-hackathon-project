"""End-to-end AIHireX analysis workflow."""

from __future__ import annotations

import logging
import tempfile
from pathlib import Path
from typing import Any, BinaryIO

from aihix.explainability import ExplainabilityAgent
from aihix.fraud_detector import FraudDetector
from aihix.jd_parser import JDParser
from aihix.ranker import CandidateRanker
from aihix.resume_parser import ResumeParser
from aihix.scorer import CandidateScorer
from aihix.semantic_matcher import SemanticMatcher

logger = logging.getLogger(__name__)


class AIHireXPipeline:
    """Coordinate parsing, matching, scoring, fraud checks, ranking, and explanations."""

    def __init__(self, matcher: SemanticMatcher | None = None) -> None:
        self.jd_parser = JDParser()
        self.resume_parser = ResumeParser()
        self.matcher = matcher or SemanticMatcher()
        self.scorer = CandidateScorer()
        self.fraud_detector = FraudDetector()
        self.ranker = CandidateRanker()
        self.explainer = ExplainabilityAgent()

    def analyze_paths(self, jd_text: str, resume_paths: list[str | Path]) -> list[dict[str, Any]]:
        """Analyze resumes stored on disk."""

        jd_data = self.jd_parser.analyze_jd(jd_text)
        candidates: list[dict[str, Any]] = []

        for resume_path in resume_paths:
            try:
                profile = self.resume_parser.parse_resume(resume_path)
                semantic_score = self.matcher.compute_similarity(jd_text, profile.get("raw_text", ""))
                score_details = self.scorer.score(profile, jd_data, semantic_score)
                fraud = self.fraud_detector.analyze(profile)
                candidates.append({**profile, **score_details, **fraud, "jd_data": jd_data})
            except Exception:
                logger.exception("Candidate analysis failed for %s", resume_path)

        ranked = self.ranker.rank_candidates(candidates)
        for candidate in ranked:
            candidate["explanation"] = self.explainer.generate_explanation(
                candidate,
                jd_data,
                candidate,
                rank=candidate["rank"],
            )
        return ranked

    def analyze_uploads(self, jd_text: str, uploaded_resumes: list[BinaryIO]) -> list[dict[str, Any]]:
        """Persist uploaded files temporarily and analyze them."""

        with tempfile.TemporaryDirectory() as temp_dir:
            paths: list[Path] = []
            for upload in uploaded_resumes:
                filename = Path(getattr(upload, "name", "resume.pdf")).name
                path = Path(temp_dir) / filename
                data = upload.read()
                path.write_bytes(data)
                paths.append(path)
            return self.analyze_paths(jd_text, paths)
