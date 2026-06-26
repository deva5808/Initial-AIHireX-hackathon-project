from aihix.scorer import CandidateScorer


def test_candidate_scorer_returns_weighted_score() -> None:
    candidate = {
        "skills": ["python", "aws"],
        "experience": ["3 years Python developer"],
        "projects": ["Resume matcher"],
        "certifications": ["AWS Certified"],
        "education": ["Bachelor of Technology"],
    }
    jd = {
        "mandatory_skills": ["python"],
        "preferred_skills": ["aws", "docker"],
        "experience": "2 years experience",
        "education": "Bachelor degree",
    }
    score = CandidateScorer().score(candidate, jd, semantic_score=88)
    assert 0 <= score["final_score"] <= 100
    assert score["skill_score"] > 70
