from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import quote_plus

import requests


@dataclass(frozen=True)
class Job:
    id: str
    title: str
    company: str
    location: str
    description: str
    url: str
    salary_min: float | None = None
    salary_max: float | None = None
    salary_predicted: bool = False
    source: str = "Adzuna"


COUNTRIES = {
    "Singapore": ("sg", "SGD", "S$"),
    "United Kingdom": ("gb", "GBP", "£"),
    "United States": ("us", "USD", "$"),
    "Australia": ("au", "AUD", "A$"),
    "Canada": ("ca", "CAD", "C$"),
    "India": ("in", "INR", "₹"),
}


def search_jobs(
    app_id: str,
    app_key: str,
    country_code: str,
    keywords: str,
    location: str,
    results_per_page: int = 20,
) -> list[Job]:
    if not app_id or not app_key:
        raise ValueError("Add your free Adzuna APP_ID and APP_KEY to .env first.")
    url = f"https://api.adzuna.com/v1/api/jobs/{country_code}/search/1"
    response = requests.get(
        url,
        params={
            "app_id": app_id,
            "app_key": app_key,
            "what": keywords,
            "where": location,
            "results_per_page": results_per_page,
            "content-type": "application/json",
            "sort_by": "date",
        },
        headers={"Accept": "application/json"},
        timeout=20,
    )
    response.raise_for_status()
    return [_to_job(item) for item in response.json().get("results", [])]


def _to_job(item: dict[str, Any]) -> Job:
    return Job(
        id=str(item.get("id", "")),
        title=str(item.get("title", "Untitled role")),
        company=str(item.get("company", {}).get("display_name", "Company not listed")),
        location=str(item.get("location", {}).get("display_name", "Location not listed")),
        description=str(item.get("description", "")),
        url=str(item.get("redirect_url", "")),
        salary_min=_number(item.get("salary_min")),
        salary_max=_number(item.get("salary_max")),
        salary_predicted=bool(item.get("salary_is_predicted", False)),
    )


def _number(value: object) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def external_search_urls(keywords: str, location: str) -> dict[str, str]:
    query = quote_plus(keywords)
    place = quote_plus(location)
    return {
        "Indeed": f"https://www.indeed.com/jobs?q={query}&l={place}",
        "LinkedIn": f"https://www.linkedin.com/jobs/search/?keywords={query}&location={place}",
    }

