"""Rule-grounded candidate explanations."""

from __future__ import annotations

from typing import Any


class ExplainabilityAgent:
    """Generate ranking explanations from provided candidate and JD data only."""

    def generate_explanation(
        self,
        candidate_profile: dict[str, Any],
        jd_requirements: dict[str, Any],
        score_details: dict[str, Any],
        rank: int | None = None,
    ) -> str:
        """Create a concise explanation without inventing facts."""

        candidate_skills = set(candidate_profile.get("skills") or [])
        required = set(jd_requirements.get("mandatory_skills") or [])
        preferred = set(jd_requirements.get("preferred_skills") or [])
        matched_required = sorted(required & candidate_skills)
        matched_preferred = sorted(preferred & candidate_skills)
        missing_required = sorted(required - candidate_skills)

        heading = f"Candidate ranked #{rank} because:" if rank else "Candidate ranking rationale:"
        reasons = []
        if matched_required:
            reasons.append(f"Strong match for mandatory skills: {', '.join(matched_required)}.")
        if matched_preferred:
            reasons.append(f"Also matches preferred skills: {', '.join(matched_preferred)}.")
        if candidate_profile.get("experience"):
            reasons.append("Relevant experience details were found in the resume.")
        if candidate_profile.get("projects"):
            reasons.append("Project portfolio information was found.")
        if candidate_profile.get("certifications"):
            reasons.append("Certification information was found.")
        if not reasons:
            reasons.append("The candidate has limited structured evidence against the JD.")

        lines = [heading, *[f"- {reason}" for reason in reasons]]
        lines.append(f"- Final score: {score_details.get('final_score', 0)}.")
        if missing_required:
            lines.append("")
            lines.append("Missing:")
            lines.extend(f"- {skill}" for skill in missing_required)
        return "\n".join(lines)
