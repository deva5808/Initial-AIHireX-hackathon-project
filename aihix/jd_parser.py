"""Job description parser."""

from __future__ import annotations

import re
from typing import Any

from aihix.text_utils import clean_text, extract_skills


class JDParser:
    """Analyze a raw job description and extract structured requirements."""

    MANDATORY_MARKERS = ("required", "must have", "mandatory", "minimum", "responsibilities")
    PREFERRED_MARKERS = ("preferred", "nice to have", "good to have", "plus", "bonus")

    def analyze_jd(self, text: str) -> dict[str, Any]:
        """Return role, required skills, preferred skills, experience, and education."""

        normalized = clean_text(text)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        role = self._extract_role(lines, normalized)
        mandatory_text = self._collect_marked_text(lines, self.MANDATORY_MARKERS) or normalized
        preferred_text = self._collect_marked_text(lines, self.PREFERRED_MARKERS)

        mandatory_skills = extract_skills(mandatory_text)
        preferred_skills = [skill for skill in extract_skills(preferred_text) if skill not in mandatory_skills]

        return {
            "role": role,
            "mandatory_skills": mandatory_skills,
            "preferred_skills": preferred_skills,
            "experience": self._extract_experience(normalized),
            "education": self._extract_education(normalized),
            "raw_text": normalized,
        }

    def _extract_role(self, lines: list[str], text: str) -> str:
        role_patterns = [
            r"(?:job title|role|position)\s*[:\-]\s*([A-Za-z0-9 /&,+#.-]{3,80})",
            r"we are hiring(?: for)?\s+(?:a|an)?\s*([A-Za-z0-9 /&,+#.-]{3,80})",
        ]
        for pattern in role_patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                return match.group(1).strip(" .")
        return lines[0][:80] if lines else ""

    def _collect_marked_text(self, lines: list[str], markers: tuple[str, ...]) -> str:
        collected: list[str] = []
        capture = False
        for line in lines:
            lower = line.lower()
            if any(marker in lower for marker in markers):
                capture = True
                collected.append(line)
                continue
            if capture and re.match(r"^[A-Z][A-Za-z ]{2,40}:?$", line):
                capture = False
            elif capture:
                collected.append(line)
        return " ".join(collected)

    def _extract_experience(self, text: str) -> str:
        patterns = [
            r"(\d+\+?\s*(?:-\s*\d+\+?)?\s*years?\s+(?:of\s+)?(?:relevant\s+)?experience)",
            r"(?:experience required|required experience|minimum experience)\s*[:\-]?\s*([^.]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""

    def _extract_education(self, text: str) -> str:
        match = re.search(
            r"((?:bachelor'?s?|master'?s?|ph\.?d\.?|b\.?tech|m\.?tech|degree|diploma)[^.]{0,120})",
            text,
            flags=re.IGNORECASE,
        )
        return match.group(1).strip() if match else ""
