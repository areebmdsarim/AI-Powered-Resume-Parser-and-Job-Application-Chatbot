from app.matching.matcher import match_resume_to_all_roles, match_resume_to_role
from app.matching.roles import JOB_ROLES, ROLES_BY_ID
from app.models import ParsedResume


def test_strong_developer_resume_qualifies():
    resume = ParsedResume(
        name="Jane Doe",
        email="jane@example.com",
        skills=["python", "java", "javascript", "sql", "git", "data structures", "algorithms", "rest api"],
        education=["Bachelor of Technology in Computer Science"],
        experience_years=3,
    )
    result = match_resume_to_role(resume, ROLES_BY_ID["developer"])
    assert result.qualified is True
    assert result.confidence >= 60


def test_weak_resume_does_not_qualify():
    resume = ParsedResume(
        name="Alex Kim",
        email="alex@example.com",
        skills=["html", "css"],
        education=["Bachelor of Arts in History"],
        experience_years=None,
    )
    result = match_resume_to_role(resume, ROLES_BY_ID["developer"])
    assert result.qualified is False


def test_match_all_roles_sorted_by_confidence():
    resume = ParsedResume(
        name="Priya Sharma",
        skills=["manual testing", "automation testing", "selenium", "sql", "jira", "test case design"],
        education=["Bachelor of Science in Computer Science"],
        experience_years=2,
    )
    results = match_resume_to_all_roles(resume, JOB_ROLES)
    assert results[0].role_id == "tester"
    assert results == sorted(results, key=lambda r: r.confidence, reverse=True)
