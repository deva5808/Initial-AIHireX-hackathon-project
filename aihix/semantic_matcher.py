"""Semantic resume-to-JD matching."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from aihix.config import settings
from aihix.text_utils import clamp_score


class SemanticMatcher:
    """Generate embeddings and compute semantic similarity scores."""

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or settings.model_name
        self.model = SentenceTransformer(self.model_name)

    @lru_cache(maxsize=512)
    def generate_embedding(self, text: str) -> tuple[float, ...]:
        """Generate a normalized embedding for text and cache repeated calls."""

        clean = (text or "").strip()
        if not clean:
            return tuple()
        embedding = self.model.encode(clean, normalize_embeddings=True, show_progress_bar=False)
        return tuple(float(value) for value in embedding)

    def compute_similarity(self, jd_text: str, resume_text: str) -> float:
        """Return cosine similarity as a 0-100 score."""

        jd_embedding = self.generate_embedding(jd_text)
        resume_embedding = self.generate_embedding(resume_text)
        if not jd_embedding or not resume_embedding:
            return 0.0
        jd_vector = np.array(jd_embedding, dtype=np.float32).reshape(1, -1)
        resume_vector = np.array(resume_embedding, dtype=np.float32).reshape(1, -1)
        index = faiss.IndexFlatIP(jd_vector.shape[1])
        index.add(jd_vector)
        distances, _ = index.search(resume_vector, 1)
        score = float(distances[0][0])
        return clamp_score(float(score) * 100)
