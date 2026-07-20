from __future__ import annotations

from dotenv import load_dotenv

from src.graph import build_graph
from src.models import initial_state


def read_multiline(label: str) -> str:
    print(f"{label} (finish with a line containing only END):")
    lines: list[str] = []
    while True:
        line = input()
        if line.strip() == "END":
            return "\n".join(lines).strip()
        lines.append(line)


def main() -> None:
    load_dotenv()
    print("AI Job Application Assistant (Ollama local mode by default)\n")
    company = input("Company name: ").strip()
    role_title = input("Role title: ").strip()
    cv_text = read_multiline("CV text")
    job_description = read_multiline("Job description")

    try:
        result = build_graph().invoke(initial_state(company, role_title, cv_text, job_description))
    except Exception as exc:
        print(f"\nError: {exc}")
        return
    if result["error"]:
        print(f"\nError: {result['error']}")
        return

    print(f"\nMatch score: {result['match_score']}/100")
    print("Matching strengths:", *(f"\n- {item}" for item in result["matching_strengths"]))
    print("Missing or unclear requirements:", *(f"\n- {item}" for item in result["missing_requirements"]))
    print(f"\nTailored CV summary:\n{result['tailored_summary']}")
    print(f"\nCover letter:\n{result['cover_letter']}")
    print("\nQuality review feedback:", *(f"\n- {item}" for item in result["review_feedback"]))
    print(f"\nSaved application filename: {result['saved_file']}")
    print("\nReview all generated content before using it. This tool never submits applications.")


if __name__ == "__main__":
    main()
