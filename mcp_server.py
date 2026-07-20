from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP

APPLICATIONS_DIR = Path(__file__).parent / "data" / "applications"
mcp = FastMCP("job-application-storage")


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "unknown"


def save_application_file(application_json: str, directory: Path = APPLICATIONS_DIR) -> str:
    data = json.loads(application_json)
    if not isinstance(data, dict):
        raise ValueError("application_json must contain a JSON object")
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    filename = f"{stamp}_{_slug(str(data.get('company', 'unknown')))}_{_slug(str(data.get('role_title', 'unknown')))}.json"
    path = directory / filename
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)


@mcp.tool()
def save_application(application_json: str) -> str:
    """Save a completed job application JSON object and return its filename."""
    return save_application_file(application_json)


@mcp.tool()
def list_applications() -> list[str]:
    """List saved application JSON filenames."""
    APPLICATIONS_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(path.name for path in APPLICATIONS_DIR.glob("*.json"))


if __name__ == "__main__":
    mcp.run(transport="stdio")

