from __future__ import annotations

import json
import os
from typing import TypeVar

from openai import OpenAI
from pydantic import BaseModel

from .models import ApplicationResult, MatchResult, RequirementsResult, ReviewResult

T = TypeVar("T", bound=BaseModel)

SYSTEM_PROMPT = """You are a careful job-application assistant. Use only facts explicitly present in the CV.
Never invent experience, employers, skills, qualifications, certifications, education, dates, achievements,
business results, or numerical metrics. Mark absent or ambiguous evidence as missing or unclear."""

PROMPTS = {
    "requirements": "Extract the important skills and requirements from this job description:\n{job_description}",
    "match": "Compare the CV against the requirements. Score 0-100 based only on CV evidence.\nCV:\n{cv_text}\n\nRequirements:\n{requirements}",
    "generate": "Write a concise tailored professional CV summary and cover letter. Do not add unsupported claims.\nCompany: {company}\nRole: {role_title}\nCV:\n{cv_text}\n\nRequirements:\n{requirements}\nMissing or unclear:\n{missing}",
    "review": "Review this application for professionalism, relevance, and any claim not supported by the CV. Fail it if unsupported claims exist.\nCV:\n{cv_text}\n\nSummary:\n{summary}\n\nCover letter:\n{cover_letter}",
    "revise": "Revise the summary and cover letter once using the feedback. Remove unsupported claims.\nCV:\n{cv_text}\nFeedback:\n{feedback}\nSummary:\n{summary}\nCover letter:\n{cover_letter}",
}


def _client() -> tuple[OpenAI, str, str]:
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    if provider == "ollama":
        client = OpenAI(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            api_key="ollama",  # Ollama requires a value but does not use it.
        )
        return client, os.getenv("OLLAMA_MODEL", "qwen3:8b"), provider
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "replace_with_your_key":
            raise RuntimeError("OPENAI_API_KEY is missing. Add it to .env or use LLM_PROVIDER=ollama.")
        return OpenAI(api_key=api_key), os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), provider
    raise RuntimeError("LLM_PROVIDER must be either 'ollama' or 'openai'.")


def _structured(prompt: str, schema: type[T]) -> T:
    client, model, provider = _client()
    try:
        if provider == "ollama":
            schema_prompt = (
                f"{prompt}\n\nReturn only a JSON object matching this schema exactly:\n"
                f"{json.dumps(schema.model_json_schema())}"
            )
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": schema_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0,
            )
            content = response.choices[0].message.content
            if not content:
                raise ValueError("Ollama returned no content.")
            return schema.model_validate_json(content)
        response = client.responses.parse(
            model=model,
            input=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
            text_format=schema,
        )
        if response.output_parsed is None:
            raise ValueError("The model returned no structured result.")
        return response.output_parsed
    except Exception as exc:
        name = "Ollama" if provider == "ollama" else "OpenAI"
        hint = " Make sure Ollama is running and the configured model has been pulled." if provider == "ollama" else ""
        raise RuntimeError(f"{name} request or structured output failed: {exc}.{hint}") from exc


def extract_requirements(job_description: str) -> RequirementsResult:
    return _structured(PROMPTS["requirements"].format(job_description=job_description), RequirementsResult)


def analyze_match(cv_text: str, requirements: list[dict]) -> MatchResult:
    return _structured(PROMPTS["match"].format(cv_text=cv_text, requirements=requirements), MatchResult)


def generate_application(company: str, role_title: str, cv_text: str, requirements: list[dict], missing: list[str]) -> ApplicationResult:
    return _structured(PROMPTS["generate"].format(company=company, role_title=role_title, cv_text=cv_text, requirements=requirements, missing=missing), ApplicationResult)


def review_application(cv_text: str, summary: str, cover_letter: str) -> ReviewResult:
    return _structured(PROMPTS["review"].format(cv_text=cv_text, summary=summary, cover_letter=cover_letter), ReviewResult)


def revise_application(cv_text: str, summary: str, cover_letter: str, feedback: list[str]) -> ApplicationResult:
    return _structured(PROMPTS["revise"].format(cv_text=cv_text, feedback=feedback, summary=summary, cover_letter=cover_letter), ApplicationResult)
