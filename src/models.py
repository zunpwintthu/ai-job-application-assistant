from __future__ import annotations

from typing import TypedDict

from pydantic import BaseModel, Field


class Requirement(BaseModel):
    name: str
    details: str = ""
    required: bool = True


class RequirementsResult(BaseModel):
    requirements: list[Requirement]


class MatchResult(BaseModel):
    match_score: int = Field(ge=0, le=100)
    matching_strengths: list[str]
    missing_requirements: list[str]


class ApplicationResult(BaseModel):
    tailored_summary: str
    cover_letter: str


class ReviewResult(BaseModel):
    review_passed: bool
    review_feedback: list[str]


class ApplicationState(TypedDict):
    company: str
    role_title: str
    cv_text: str
    job_description: str
    requirements: list[dict]
    match_score: int
    matching_strengths: list[str]
    missing_requirements: list[str]
    tailored_summary: str
    cover_letter: str
    review_passed: bool
    review_feedback: list[str]
    revision_count: int
    saved_file: str
    error: str


def initial_state(company: str, role_title: str, cv_text: str, job_description: str) -> ApplicationState:
    return {
        "company": company,
        "role_title": role_title,
        "cv_text": cv_text,
        "job_description": job_description,
        "requirements": [],
        "match_score": 0,
        "matching_strengths": [],
        "missing_requirements": [],
        "tailored_summary": "",
        "cover_letter": "",
        "review_passed": False,
        "review_feedback": [],
        "revision_count": 0,
        "saved_file": "",
        "error": "",
    }

