from pathlib import Path

from app.parsing.parser import parse_resume

SAMPLES = Path(__file__).parent / "sample_resumes"


def _load(name: str) -> str:
    return (SAMPLES / name).read_text(encoding="utf-8")


def test_parses_developer_resume():
    resume = parse_resume(_load("john_doe.txt"))
    assert resume.name == "John Doe"
    assert resume.email == "john.doe@example.com"
    assert resume.phone
    assert "python" in resume.skills
    assert "react" in resume.skills
    assert resume.education
    assert resume.experience_years and resume.experience_years >= 2


def test_parses_tester_resume():
    resume = parse_resume(_load("priya_sharma.txt"))
    assert resume.name == "Priya Sharma"
    assert "selenium" in resume.skills
    assert "manual testing" in resume.skills
    assert resume.experience_years and resume.experience_years >= 1


def test_parses_sparse_resume_gracefully():
    resume = parse_resume(_load("fresh_grad.txt"))
    assert resume.email == "alex.kim@example.com"
    assert resume.skills == ["css", "html"]
    assert resume.experience_years is None


def test_combined_header_on_its_own_line_closes_education_section():
    text = (
        "Jane Doe\n"
        "jane@example.com\n"
        "Education\n"
        "Bachelor of Technology, Computer Science, State University\n"
        "Certifications & Achievements\n"
        "Winner, State Hackathon 2023\n"
        "AWS Certified Solutions Architect\n"
    )
    resume = parse_resume(text)
    assert resume.education == [
        "Bachelor of Technology, Computer Science, State University"
    ]
    assert "Winner" not in " ".join(resume.education)


def test_flattened_education_block_is_truncated_at_embedded_header():
    text = (
        "Jane Doe\n"
        "jane@example.com\n"
        "Education\n"
        "Bachelor of Technology, Computer Science, State University, "
        "GPA 8.5/10, CERTIFICATIONS & ACHIEVEMENTS, Winner State Hackathon 2023, "
        "AWS Certified Solutions Architect\n"
    )
    resume = parse_resume(text)
    assert len(resume.education) == 1
    assert "GPA 8.5/10" in resume.education[0]
    assert "Hackathon" not in resume.education[0]
    assert "CERTIFICATIONS" not in resume.education[0].upper()
