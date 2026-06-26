from aihix.jd_parser import JDParser


def test_jd_parser_extracts_skills() -> None:
    jd = """
    Role: AI Engineer
    Required skills: Python, FastAPI, Machine Learning
    Preferred: Docker and AWS
    Minimum 3 years experience
    Bachelor degree required
    """
    parsed = JDParser().analyze_jd(jd)
    assert parsed["role"] == "AI Engineer"
    assert "python" in parsed["mandatory_skills"]
    assert "aws" in parsed["preferred_skills"]
