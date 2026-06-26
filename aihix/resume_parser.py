"""PDF resume parsing utilities."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import fitz

from aihix.text_utils import clean_text, extract_skills, split_lines

logger = logging.getLogger(__name__)


class ResumeParser:
    """Parse candidate resumes from PDF files into JSON-compatible dictionaries."""

    SECTION_ALIASES = {
        "education": ("education", "academic background", "qualifications"),
        "experience": ("experience", "work experience", "employment", "professional experience"),
        "certifications": ("certifications", "certificates", "licenses"),
        "projects": ("projects", "portfolio", "academic projects"),
        "skills": ("skills", "technical skills", "key skills", "core competencies"),
    }

    def parse_resume(self, pdf_path: str | Path) -> dict[str, Any]:
        """Extract candidate details from a PDF resume."""

        try:
            path = Path(pdf_path)
            if not path.exists():
                raise FileNotFoundError(f"Resume file not found: {path}")

            raw_text = self._extract_pdf_text(path)
            text = clean_text(raw_text)
            sections = self._extract_sections(raw_text)

            candidate = {
                "name": self._extract_name(raw_text, path),
                "email": self._extract_email(text),
                "phone": self._extract_phone(text),
                "skills": self._extract_candidate_skills(raw_text, sections),
                "education": sections.get("education", []),
                "experience": sections.get("experience", []),
                "certifications": sections.get("certifications", []),
                "projects": sections.get("projects", []),
                "raw_text": text,
                "source_file": path.name,
            }
            return candidate
        except Exception as exc:
            logger.exception("Failed to parse resume %s", pdf_path)
            return {
                "name": Path(str(pdf_path)).stem,
                "email": "",
                "phone": "",
                "skills": [],
                "education": [],
                "experience": [],
                "certifications": [],
                "projects": [],
                "raw_text": "",
                "source_file": Path(str(pdf_path)).name,
                "error": str(exc),
            }

    def _extract_pdf_text(self, path: Path) -> str:
        with fitz.open(path) as document:
            return "\n".join(page.get_text("text") for page in document)

    def _extract_email(self, text: str) -> str:
        match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        return match.group(0) if match else ""

    def _extract_phone(self, text: str) -> str:
        match = re.search(r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3,5}\)?[-.\s]?)?\d{3,5}[-.\s]?\d{4}", text)
        return match.group(0).strip() if match else ""

    def _extract_name(self, raw_text: str, path: Path) -> str:
        for line in split_lines(raw_text)[:8]:
            if "@" in line or re.search(r"\d", line):
                continue
            if 2 <= len(line.split()) <= 5 and len(line) <= 80:
                return line
        return path.stem.replace("_", " ").replace("-", " ").title()

    def _extract_sections(self, raw_text: str) -> dict[str, list[str]]:
        lines = split_lines(raw_text)
        sections: dict[str, list[str]] = {key: [] for key in self.SECTION_ALIASES}
        current: str | None = None

        for line in lines:
            normalized = re.sub(r"[^a-z ]", "", line.lower()).strip()
            matched_section = self._match_section(normalized)
            if matched_section:
                current = matched_section
                continue
            if current and len(line) > 2:
                sections[current].append(line)
        return sections

    def _match_section(self, normalized_line: str) -> str | None:
        for section, aliases in self.SECTION_ALIASES.items():
            if normalized_line in aliases or any(normalized_line.startswith(alias) for alias in aliases):
                return section
        return None

    def _extract_candidate_skills(self, raw_text: str, sections: dict[str, list[str]]) -> list[str]:
        skill_text = " ".join(sections.get("skills") or []) or raw_text
        detected = extract_skills(skill_text)
        if detected:
            return detected
        return extract_skills(raw_text)
