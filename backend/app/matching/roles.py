"""Static catalogue of job roles offered by the chatbot.

Each role carries the attributes the assignment asks for: required skills,
qualifications, and years of experience. Kept as plain data (not DB-backed)
since the assignment scope doesn't call for persistence.
"""
from __future__ import annotations

from app.models import JobRole

JOB_ROLES: list[JobRole] = [
    JobRole(
        id="developer",
        title="Software Developer",
        description=(
            "Builds and maintains web/backend applications, writes clean "
            "maintainable code and collaborates with cross-functional teams."
        ),
        required_skills=[
            "python", "java", "javascript", "sql", "git",
            "data structures", "algorithms", "rest api",
        ],
        preferred_skills=["docker", "react", "aws", "typescript"],
        min_experience_years=1,
        qualifications=[
            "bachelor", "b.tech", "b.e", "bsc", "computer science",
            "software engineering", "information technology",
        ],
    ),
    JobRole(
        id="tester",
        title="Software Tester (QA)",
        description=(
            "Designs test plans, executes manual and automated tests, and "
            "tracks defects to ensure product quality."
        ),
        required_skills=[
            "manual testing", "test case design", "bug tracking",
            "selenium", "sql", "jira", "automation testing",
        ],
        preferred_skills=["python", "postman", "api testing", "cypress"],
        min_experience_years=0.5,
        qualifications=[
            "bachelor", "b.tech", "b.e", "bsc", "computer science",
            "information technology", "diploma",
        ],
    ),
    JobRole(
        id="data_analyst",
        title="Data Analyst",
        description=(
            "Analyzes datasets, builds dashboards and reports, and surfaces "
            "actionable insights for business stakeholders."
        ),
        required_skills=[
            "sql", "excel", "python", "data visualization",
            "statistics", "tableau", "power bi",
        ],
        preferred_skills=["pandas", "numpy", "r", "power query"],
        min_experience_years=1,
        qualifications=[
            "bachelor", "b.tech", "bsc", "statistics", "mathematics",
            "economics", "computer science", "data science",
        ],
    ),
    JobRole(
        id="data_scientist",
        title="Data Scientist",
        description=(
            "Builds machine learning models and statistical analyses to "
            "solve business problems end-to-end."
        ),
        required_skills=[
            "python", "machine learning", "statistics", "pandas",
            "numpy", "scikit-learn", "sql",
        ],
        preferred_skills=["deep learning", "tensorflow", "pytorch", "nlp"],
        min_experience_years=2,
        qualifications=[
            "master", "m.tech", "msc", "bachelor", "computer science",
            "statistics", "data science", "mathematics",
        ],
    ),
]

ROLES_BY_ID: dict[str, JobRole] = {role.id: role for role in JOB_ROLES}
