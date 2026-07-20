from __future__ import annotations

import re
from dataclasses import dataclass
from statistics import median

from .job_search import Job

STOPWORDS = {
    "about", "after", "also", "and", "are", "been", "being", "but", "can", "for", "from",
    "have", "into", "job", "more", "our", "role", "that", "the", "their", "this", "with", "will",
    "work", "you", "your", "years", "experience", "required", "preferred", "skills", "team",
}

KNOWN_SKILLS = {
    "python", "java", "javascript", "typescript", "react", "angular", "vue", "node", "sql", "nosql",
    "aws", "azure", "gcp", "docker", "kubernetes", "git", "linux", "excel", "tableau", "power bi",
    "machine learning", "data analysis", "project management", "agile", "scrum", "communication",
    "leadership", "sales", "marketing", "finance", "accounting", "customer service", "rest api",
    "langchain", "langgraph", "openai", "pandas", "numpy", "tensorflow", "pytorch", "fastapi", "django",
}


@dataclass(frozen=True)
class JobMatch:
    job: Job
    score: int
    matching_terms: tuple[str, ...]
    missing_terms: tuple[str, ...]
    salary_min: float | None
    salary_max: float | None
    salary_label: str


def rank_jobs(cv_text: str, jobs: list[Job]) -> list[JobMatch]:
    cv_terms = _terms(cv_text)
    known_salaries = [
        (job.salary_min + job.salary_max) / 2
        for job in jobs
        if job.salary_min is not None and job.salary_max is not None
    ]
    market_mid = median(known_salaries) if known_salaries else None
    matches = [_match_job(cv_terms, job, market_mid) for job in jobs]
    return sorted(matches, key=lambda item: item.score, reverse=True)


def _match_job(cv_terms: set[str], job: Job, market_mid: float | None) -> JobMatch:
    description_terms = _terms(f"{job.title} {job.description}")
    skill_terms = {skill for skill in KNOWN_SKILLS if skill in description_terms}
    requirements = skill_terms or set(sorted(description_terms, key=len, reverse=True)[:20])
    matching = requirements & cv_terms
    missing = requirements - cv_terms
    coverage = len(matching) / len(requirements) if requirements else 0
    title_terms = _terms(job.title)
    title_coverage = len(title_terms & cv_terms) / len(title_terms) if title_terms else 0
    score = round(min(100, (coverage * 80) + (title_coverage * 20)))

    salary_min, salary_max = job.salary_min, job.salary_max
    if salary_min is not None or salary_max is not None:
        salary_label = "Advertised estimate" if job.salary_predicted else "Advertised range"
    elif market_mid is not None:
        salary_min, salary_max = round(market_mid * 0.9), round(market_mid * 1.1)
        salary_label = "Market estimate from these search results"
    else:
        salary_label = "Salary unavailable"
    return JobMatch(
        job=job,
        score=score,
        matching_terms=tuple(sorted(matching)[:8]),
        missing_terms=tuple(sorted(missing)[:8]),
        salary_min=salary_min,
        salary_max=salary_max,
        salary_label=salary_label,
    )


def _terms(text: str) -> set[str]:
    normalized = re.sub(r"[^a-z0-9+#.]+", " ", text.lower())
    words = {word for word in normalized.split() if len(word) > 2 and word not in STOPWORDS}
    phrases = {skill for skill in KNOWN_SKILLS if skill in normalized}
    return words | phrases
