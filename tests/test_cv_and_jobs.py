from src.job_search import Job, external_search_urls
from src.matcher import rank_jobs


def test_job_ranking_prefers_matching_skills():
    jobs = [
        Job("1", "Python Developer", "Acme", "Remote", "Python SQL Git", "https://example.com/1"),
        Job("2", "Sales Manager", "Beta", "Remote", "Sales leadership", "https://example.com/2"),
    ]
    matches = rank_jobs("Python developer experienced with SQL and Git", jobs)
    assert matches[0].job.id == "1"
    assert matches[0].score > matches[1].score


def test_salary_uses_market_estimate_when_job_has_no_range():
    jobs = [
        Job("1", "Python Developer", "Acme", "Remote", "Python", "", 80_000, 100_000),
        Job("2", "Python Engineer", "Beta", "Remote", "Python", ""),
    ]
    result = {match.job.id: match for match in rank_jobs("Python", jobs)}["2"]
    assert result.salary_min == 81_000
    assert result.salary_max == 99_000
    assert "Market estimate" in result.salary_label


def test_external_search_urls_are_encoded():
    urls = external_search_urls("data analyst", "New York")
    assert "data+analyst" in urls["Indeed"]
    assert "New+York" in urls["LinkedIn"]

