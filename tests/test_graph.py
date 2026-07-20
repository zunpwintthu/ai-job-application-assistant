import json

import pytest
from pydantic import ValidationError

from mcp_server import save_application_file
from src.graph import build_graph, route_after_review, validate_input
from src.models import (
    ApplicationResult,
    MatchResult,
    Requirement,
    RequirementsResult,
    ReviewResult,
    initial_state,
)


def test_missing_input_validation():
    state = initial_state("", "Engineer", "CV", "Description")
    assert "company" in validate_input(state)["error"]


def test_successful_validation():
    state = initial_state("Acme", "Engineer", "CV", "Description")
    assert validate_input(state) == {"error": ""}


def test_quality_review_pass_routing():
    state = initial_state("Acme", "Engineer", "CV", "JD")
    state["review_passed"] = True
    assert route_after_review(state) == "save"


def test_quality_review_failure_routing():
    state = initial_state("Acme", "Engineer", "CV", "JD")
    assert route_after_review(state) == "revise"


def test_maximum_one_revision():
    reviews = iter([
        ReviewResult(review_passed=False, review_feedback=["Fix claim"]),
        ReviewResult(review_passed=False, review_feedback=["Still needs user review"]),
    ])
    revisions = []

    graph = build_graph(
        extract=lambda _: RequirementsResult(requirements=[Requirement(name="Python")]),
        analyze=lambda *_: MatchResult(match_score=70, matching_strengths=["Python"], missing_requirements=[]),
        generate=lambda *_: ApplicationResult(tailored_summary="Summary", cover_letter="Letter"),
        review=lambda *_: next(reviews),
        revise=lambda *_: revisions.append(True) or ApplicationResult(tailored_summary="Revised", cover_letter="Revised letter"),
        saver=lambda _: "saved.json",
    )
    result = graph.invoke(initial_state("Acme", "Engineer", "CV", "JD"))
    assert result["revision_count"] == 1
    assert len(revisions) == 1
    assert result["saved_file"] == "saved.json"


def test_match_score_range_validation():
    with pytest.raises(ValidationError):
        MatchResult(match_score=101, matching_strengths=[], missing_requirements=[])


def test_mcp_save_tool_behavior(tmp_path):
    payload = {"company": "Acme & Co", "role_title": "Python Engineer", "match_score": 80}
    saved = save_application_file(json.dumps(payload), tmp_path)
    saved_path = tmp_path / saved.split("/")[-1]
    assert saved_path.exists()
    assert "acme-co_python-engineer" in saved_path.name
    assert json.loads(saved_path.read_text())["match_score"] == 80

