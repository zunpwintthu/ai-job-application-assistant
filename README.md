# AI Job Application Assistant

A beginner-friendly command-line project that compares a CV with a job description, generates evidence-based application content, reviews it once, and saves the result through a local MCP server. It prepares drafts only—it never submits an application.

## Architecture

```text
User
  |
  v
Python CLI
  |
  v
LangGraph Workflow
  |
  +--> OpenAI LLM
  |
  +--> MCP Client
          |
          v
      MCP Server
          |
          v
   Application JSON Files
```

LangGraph runs this workflow:

```text
validate_input -> extract_requirements -> analyze_cv_match
  -> generate_application -> quality_review
       | passed (or already revised) -> save_application
       | failed -> revise_application -> quality_review
```

The shared state is defined in `src/models.py`. Conditional edges stop invalid input and allow at most one revision. A second failed review is preserved as feedback and the draft is saved for human review.

## What OpenAI and MCP do

The OpenAI Responses API provides structured requirement extraction, CV comparison, a 0–100 score, writing, review, and revision. Prompts tell the model to rely only on CV evidence; missing evidence must remain missing or unclear.

The save node does not write files directly. `src/mcp_client.py` starts `mcp_server.py` over standard input/output and calls its `save_application` tool. The server saves JSON in `data/applications/`. Its second tool, `list_applications`, lists saved files.

## Install and configure

Python 3.10 or newer is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and replace the placeholder with your OpenAI API key. You can also change `OPENAI_MODEL`. `.env` and generated application JSON files are ignored by Git.

## Run the CLI

```bash
python app.py
```

Enter the company and role on one line. CV and job-description fields accept multiple lines; enter `END` on a line by itself to finish each field. Review the final content carefully before using it.

## Run tests

```bash
pytest
```

Tests mock all model and MCP graph dependencies, so they use no API credits. They cover validation, conditional routing, the one-revision limit, score validation, and file saving.

## Inspect the MCP server

Run the server directly over stdio:

```bash
python mcp_server.py
```

For interactive inspection, install the official MCP Inspector prerequisites and run:

```bash
npx @modelcontextprotocol/inspector python mcp_server.py
```

Then inspect or call `save_application` and `list_applications` in the browser UI. Stop the server with Ctrl+C.

## Beginner study order

1. `src/models.py` — state and structured response models.
2. `src/llm.py` — prompts and Responses API calls.
3. `src/graph.py` — nodes, edges, and routing.
4. `mcp_server.py` and `src/mcp_client.py` — MCP storage boundary.
5. `app.py` — command-line interface.
6. `tests/test_graph.py` — isolated examples of the workflow.

## Limitations

- Model output can still be imperfect; human review is mandatory.
- Plain pasted text is used rather than PDF/DOCX parsing.
- Scoring is a model assessment, not an employer decision.
- The first version has no web interface, authentication, database, or application submission.
- A draft is saved after the single allowed revision even if the second review still fails, with feedback included.

Possible improvements include document upload, deterministic skill taxonomies, configurable scoring, multiple saved versions, a web UI, stronger factual-consistency checks, and optional human approval checkpoints.

