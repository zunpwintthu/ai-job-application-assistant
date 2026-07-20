# AI Job Application Assistant

A beginner-friendly command-line project that compares a CV with a job description, generates evidence-based application content, reviews it once, and saves the result through a local MCP server. It uses free local Ollama by default, with OpenAI as an optional provider. It prepares drafts only—it never submits an application.

## Live demo

Try the deployed application: **[NorthenStar AI Job Assistant](https://northenstar-ai-job-assistant.streamlit.app/)**

Upload a PDF, DOCX, or TXT CV, search current roles, review explainable match scores, and compare salary information. Uploaded CVs are processed for the active session and are not committed to this repository.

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

The selected model provides structured requirement extraction, CV comparison, a 0–100 score, writing, review, and revision. Ollama uses its OpenAI-compatible local API and JSON mode; the optional OpenAI provider uses the Responses API. Prompts tell both providers to rely only on CV evidence; missing evidence must remain missing or unclear.

The save node does not write files directly. `src/mcp_client.py` starts `mcp_server.py` over standard input/output and calls its `save_application` tool. The server saves JSON in `data/applications/`. Its second tool, `list_applications`, lists saved files.

## Install and configure

Python 3.10 or newer is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Install [Ollama](https://ollama.com/download), then download the default local model:

```bash
ollama pull qwen3:8b
```

Copy `.env.example` to `.env`. Its default configuration uses Ollama and needs no paid API key:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen3:8b
OLLAMA_BASE_URL=http://localhost:11434/v1
```

To use OpenAI instead, set `LLM_PROVIDER=openai` and configure `OPENAI_API_KEY` and `OPENAI_MODEL`. `.env` and generated application JSON files are ignored by Git.

## Run the CLI

```bash
python app.py
```

Enter the company and role on one line. CV and job-description fields accept multiple lines; enter `END` on a line by itself to finish each field. Review the final content carefully before using it.

## Run the web dashboard

The dashboard accepts PDF, DOCX, and TXT CVs, searches live Adzuna listings, ranks each role, shows advertised or clearly labeled estimated salary ranges, and provides external Indeed and LinkedIn searches.

1. Register for free Adzuna API credentials at [developer.adzuna.com](https://developer.adzuna.com/).
2. Add the credentials to `.env`:

```env
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
```

3. Start the dashboard:

```bash
streamlit run ui.py
```

Open the local address shown in Terminal. The CV is parsed locally and is not saved by the dashboard. Live job search sends only the role keywords and location to Adzuna, not the CV. You can use manual comparison without Adzuna credentials by pasting a job description.

Match percentages are explainable skill-and-keyword coverage indicators, not predictions of hiring decisions. Salary labels distinguish advertised figures, Adzuna-predicted figures, market estimates derived from returned listings, and unavailable data.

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

- Local or hosted model output can still be imperfect; human review is mandatory.
- Ollama must remain running while the CLI processes an application.
- Local output quality and speed depend on the selected model and computer.
- Plain pasted text is used rather than PDF/DOCX parsing.
- The CLI uses pasted text; the dashboard supports PDF, DOCX, and TXT uploads. Scanned PDFs need OCR and may not extract correctly.
- Scoring is a model assessment, not an employer decision.
- The first version has no web interface, authentication, database, or application submission.
- A draft is saved after the single allowed revision even if the second review still fails, with feedback included.
- Indeed and LinkedIn are opened as user-controlled searches and are not scraped. Live in-app listings come from the authorized Adzuna API.

Possible improvements include document upload, deterministic skill taxonomies, configurable scoring, multiple saved versions, a web UI, stronger factual-consistency checks, and optional human approval checkpoints.
