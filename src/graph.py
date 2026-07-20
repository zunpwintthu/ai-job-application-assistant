from __future__ import annotations

from collections.abc import Callable

from langgraph.graph import END, START, StateGraph

from . import llm
from .mcp_client import save_application_via_mcp
from .models import ApplicationResult, ApplicationState, MatchResult, RequirementsResult, ReviewResult


def validate_input(state: ApplicationState) -> dict:
    missing = [name for name in ("company", "role_title", "cv_text", "job_description") if not state[name].strip()]
    if missing:
        return {"error": f"Missing required input: {', '.join(missing)}"}
    return {"error": ""}


def route_after_validation(state: ApplicationState) -> str:
    return "stop" if state["error"] else "continue"


def route_after_review(state: ApplicationState) -> str:
    if state["review_passed"] or state["revision_count"] >= 1:
        return "save"
    return "revise"


def build_graph(
    extract: Callable[[str], RequirementsResult] = llm.extract_requirements,
    analyze: Callable[[str, list[dict]], MatchResult] = llm.analyze_match,
    generate: Callable[..., ApplicationResult] = llm.generate_application,
    review: Callable[[str, str, str], ReviewResult] = llm.review_application,
    revise: Callable[..., ApplicationResult] = llm.revise_application,
    saver: Callable[[dict], str] = save_application_via_mcp,
):
    def extract_node(state: ApplicationState) -> dict:
        result = extract(state["job_description"])
        return {"requirements": [item.model_dump() for item in result.requirements]}

    def analyze_node(state: ApplicationState) -> dict:
        result = analyze(state["cv_text"], state["requirements"])
        return result.model_dump()

    def generate_node(state: ApplicationState) -> dict:
        result = generate(state["company"], state["role_title"], state["cv_text"], state["requirements"], state["missing_requirements"])
        return result.model_dump()

    def review_node(state: ApplicationState) -> dict:
        return review(state["cv_text"], state["tailored_summary"], state["cover_letter"]).model_dump()

    def revise_node(state: ApplicationState) -> dict:
        result = revise(state["cv_text"], state["tailored_summary"], state["cover_letter"], state["review_feedback"])
        return {**result.model_dump(), "revision_count": state["revision_count"] + 1}

    def save_node(state: ApplicationState) -> dict:
        payload = {key: value for key, value in state.items() if key not in {"saved_file", "error"}}
        return {"saved_file": saver(payload)}

    graph = StateGraph(ApplicationState)
    graph.add_node("validate_input", validate_input)
    graph.add_node("extract_requirements", extract_node)
    graph.add_node("analyze_cv_match", analyze_node)
    graph.add_node("generate_application", generate_node)
    graph.add_node("quality_review", review_node)
    graph.add_node("revise_application", revise_node)
    graph.add_node("save_application", save_node)
    graph.add_edge(START, "validate_input")
    graph.add_conditional_edges("validate_input", route_after_validation, {"stop": END, "continue": "extract_requirements"})
    graph.add_edge("extract_requirements", "analyze_cv_match")
    graph.add_edge("analyze_cv_match", "generate_application")
    graph.add_edge("generate_application", "quality_review")
    graph.add_conditional_edges("quality_review", route_after_review, {"save": "save_application", "revise": "revise_application"})
    graph.add_edge("revise_application", "quality_review")
    graph.add_edge("save_application", END)
    return graph.compile()

