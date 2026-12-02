# Interfaces, limitations, and roadmap

This document separates what is visible in the supplied source from behavior that remains unverified. A source definition alone does not prove an endpoint is mounted, reachable, secure, or running in a deployed environment. The source archive was partial: a repository screenshot later showed root-level files and folders that were not included for review.

## Repository context and review boundary

The screenshot shows a repository root containing `assets/`, `data/`, `src/`, `main.py`, `pyproject.toml`, `requirements.txt`, `uv.lock`, `.python-version`, `.gitignore`, `.env`, and an environment-example file. The source archive exposed package code but not the contents of those root-level files or all folders. Their existence is visible; their implementation, dependency pins, startup behavior, asset/data contents, and ignore rules have not been reviewed. See the [repository structure in the README](../README.md#repository-structure).

## User interface found in source

`src/crew_project/ui/app.py` builds a Gradio interface with five tabs:

1. Inputs — procurement request form, JSON import/export, Run and Resume.
2. Progress — stage status, search results, and extracted products.
3. Final Report — HTML preview, open-in-browser link, and download.
4. Observability & Metrics — token/duration summary, tool events, warnings, and tracing links.
5. Configuration — model/provider settings, keys, model profiles, and embedder selection.

The interface includes English/Arabic text and a light/dark theme toggle. The shared package source shows construction and event wiring, but root `main.py` was not supplied, so the actual launch path and deployment configuration are not verified.

## API router found in source

`src/crew_project/api/routes.py` defines a FastAPI `APIRouter` with these operations:

| Method and path | Purpose shown in source |
|---|---|
| `GET /health` | Return a simple service health response. |
| `GET /report` | Serve the generated HTML report, or return 404 if absent. |
| `GET /api/status` | Return checkpoint-file presence, report-ready state, and latest metrics if readable. |
| `POST /api/run` | Validate a `ProcurementRequest`, save a latest config, start a background thread, and return a run ID/status. |
| `POST /api/stop` | Set the shared stop signal. |

The shared archive does not show a FastAPI `app` object or `include_router()` call. Because the root `main.py` was not supplied, it is unknown whether that file mounts this router or how the web app is launched. No authentication or authorization is defined in the router file itself. A host or reverse proxy could add controls outside the reviewed source, but none can be confirmed here. Do not publish these routes as a verified deployed API until the entrypoint, access controls, and integration tests are reviewed.

## Confirmed limitations and interpretation cautions

- **Setup path not yet verified:** the screenshot shows root dependency and launcher files, but their contents were not supplied. Review and test them before publishing install/startup commands.
- **Search-site targeting is prompt-based:** websites are included in agent/task context, but `search_engine_tool` calls Tavily with the query and `max_results=5`; it does not pass a domain allowlist.
- **Relevance threshold is prompt-based:** `score_th` is part of task instructions; the shown tool does not deterministically remove lower-scoring results.
- **Brand/origin exclusion is prompt-based:** the checkbox changes instruction text. The shared source does not show a maintained evidence source or independent verification procedure for the requested exclusion.
- **Freshness is requested, not guaranteed:** the task prompt asks for currently available listings, but no inventory/price guarantee or transactional stock check is shown.
- **Extraction and reporting are external/model-dependent:** Firecrawl and LLM output quality can vary. The schema guides output shape but does not independently verify a seller's claims or price correctness.
- **Fixed output paths:** artifacts are stored under shared “latest” filenames. Concurrent jobs or old artifacts can complicate attribution; isolate outputs by run ID before supporting concurrent production use.
- **No tests are included in the supplied source archive:** a syntax-only compile passed for the 38 Python files that were provided, but unit, integration, security, and end-to-end tests were not run. Other tests may exist in unshared files.
- **Bytecode is included in the source archive:** `__pycache__` and `.pyc` files are generated artifacts, not source-of-truth files. The screenshot also shows root runtime/cache directories; their ignore rules have not been checked.

## Recommended handoff roadmap

### P0 — Verify reproducible setup

- Review `pyproject.toml`, `requirements.txt`, `uv.lock`, and `.python-version`; decide which dependency source is canonical and check for consistency.
- Inspect `main.py` to document the intended UI/API topology and test the actual startup command in a clean environment.
- Review `.env.example` and `.gitignore`; verify that the example contains no real credentials and `.env` is excluded.
- Add or locate a smoke test that verifies imports, config loading, and schema validation without calling paid services.

### P1 — Make results traceable and safer to operate

- Write each run under a run-specific directory; include `run_id` in all artifact names/metadata.
- Prevent or explicitly reject concurrent runs that would overwrite shared outputs.
- Add tests for stop/resume, checkpoint freshness, malformed tool results, and report cleanup.
- Add API authentication/authorization and document deployment-level access controls before exposing the router.

### P2 — Tighten procurement evidence and report trustworthiness

- Enforce website allowlists and score thresholds in deterministic code, not only natural-language prompts.
- Preserve source URL, observation timestamp, currency, and evidence excerpt per extracted price.
- Clarify the evidence standard for brand/origin exclusion and show uncertainty rather than presenting an unsupported binary conclusion.
- Add automated report checks for valid HTML, required sections, currency/date consistency, links, and unsupported claims.

### P3 — Improve contributor documentation

- Add example input/output fixtures with fictional or public sample data.
- Add an architecture diagram and operational runbook after startup and deployment have been verified.
- Add CI for linting, unit tests, type/schema checks, and a no-network smoke test.

## Inspection status

The docs were prepared from the partial source ZIP plus the repository-root screenshot. A non-importing syntax compile check covered the 38 Python files in the ZIP and found no syntax errors. Root files and folders visible only in the screenshot were not read. No service credentials were supplied or used, and no LLM/search/scraping calls or application launch were performed.
