# Architecture and execution flow

## System boundary

The project screenshot shows a repository root with `src/`, `assets/`, `data/`, and root files including `main.py`, `pyproject.toml`, `requirements.txt`, and `uv.lock`. The source archive exposed the `crew_project` Python package, and `core/paths.py` contains logic that supports a `src/crew_project/` layout. The contents of the screenshot-only files and folders were not supplied, so this page describes the package architecture visible in the archive rather than a verified full-repository startup or deployment topology.

## Repository and package layout

```text
repository-root/
├── assets/                   # Present in screenshot; contents not reviewed
├── data/                     # Present in screenshot; source defines runtime outputs here
├── src/
│   └── crew_project/
│       ├── agents/            # Agent/task factories and optional evaluator
│       ├── api/               # Request schemas and FastAPI router definition
│       ├── core/              # Paths, runtime config, profiles, metrics/tracing
│       ├── crew/
│       │   ├── config/        # Agent/task prompts and model profiles
│       │   ├── tools/         # Tavily, Firecrawl, stop signaling, tool events
│       │   └── run_crew.py    # Sequential CrewAI orchestration
│       ├── ui/                # Gradio UI, tabs, rendering, translations
│       └── validation/        # Pydantic output schemas
├── main.py                   # Visible in screenshot; contents not reviewed
├── pyproject.toml            # Visible in screenshot; contents not reviewed
├── requirements.txt          # Visible in screenshot; contents not reviewed
└── uv.lock                   # Visible in screenshot; contents not reviewed
```

This tree is based on the screenshot and the package files in the archive. It is not a complete file inventory; do not assume that every root or package file is listed.

## High-level flow

```text
Gradio form ──┐
              ├─ ProcurementRequest validation → run configuration
FastAPI route ┘                                      │
                                                     ▼
           Crew(Process.sequential): query → search → scrape → report
                                                     │
                                                     ▼
                              Optional evaluator → optimizer loop
                                                     │
                                                     ▼
                  saved JSON checkpoints, HTML report, metrics JSON
```

The UI calls `build_config()` in `ui/logic.py`, which validates values through the shared `ProcurementRequest` Pydantic model and writes `latest_config.json`. The FastAPI route has a corresponding request-to-config conversion in `api/schemas.py`, although the shared archive does not show a FastAPI application that includes the router. The repository-root `main.py` might define or mount an application, but it was not provided for inspection.

`crew/run_crew.py` builds four agents and four tasks, then constructs a CrewAI `Crew` with `Process.sequential`. Its ordered stages are:

1. Search-query generation.
2. Search through the configured Tavily tool.
3. Product-page extraction through Firecrawl.
4. Procurement report authoring.

Each stage writes to its configured output file. In the normal run, tasks share CrewAI's sequential task context. During resume, valid prior JSON checkpoints are injected into the first task that remains to run.

## Inputs and company context

The request values are formatted by `_prepare_inputs()` for prompt interpolation. Examples include a formatted date, websites as text, a currency-aware budget description, default specification text, and a prompt instruction reflecting the brand/origin filter setting. If a Gemini embedder profile is available, the company description is also supplied as a CrewAI `StringKnowledgeSource`; otherwise the description is placed into the first task description.

## Optional evaluator loop

If `use_evaluator` is enabled and `max_iterations` is greater than zero, `run_crew()` calls `run_evaluator_loop()` after the report is created. That loop:

- Creates an evaluator agent to check the report against selected procurement constraints.
- Stops when the report is approved or the configured attempt limit is reached.
- Otherwise creates an optimizer agent to rewrite the HTML using the evaluator's feedback.

This is a separate post-processing loop. It does not change the four numbered agents in the primary sequential crew. The evaluator's output is not a substitute for independent factual verification of the source listings.

## Runtime stop and resume

The stop control sets a shared threading event. The tools check the event before and after external calls, and CrewAI callbacks also check it. Thus the code can stop at a check point, but an in-flight provider request may need to return before the stop is observed.

Resume logic reads non-empty valid JSON checkpoint files for the query, search, and product stages. It skips completed stages and supplies their serialized results as context to the next active task. The report task is still run if it has not completed. Checkpoint files are stored at fixed paths rather than in a run-specific directory; the UI checks file timestamps for progress refresh, but the supplied source does not show a complete artifact-isolation strategy for overlapping runs. Avoid concurrent runs sharing the same output directory unless that behavior is addressed.

## Persistence map

`core/paths.py` defines the output directory as `data/ai-agent-output/` relative to the project root:

| Artifact | Filename | Purpose |
|---|---|---|
| Search queries | `step1_suggested_search_queries.json` | Stage 1 checkpoint |
| Search results | `step2_search_results.json` | Stage 2 checkpoint |
| Extracted products | `step3_result_product_details.json` | Stage 3 checkpoint |
| HTML report | `step_4_procurement_report.html` | Final report |
| Metrics | `step5_metrics.json` | Run and tool metrics |
| Latest config | `latest_config.json` | Most recently saved run inputs |

These are fixed “latest run” paths, not a documented historical run store. Although `data/` is visible in the screenshot, its complete contents were not provided; the paths above are derived from package source.

## Observability

Tool integrations append in-memory events with status, target, duration, and message. After the primary crew finishes, `run_crew.py` writes a metrics JSON containing total duration, token counts, LLM-call counts, task callback measurements, and tool warnings/events. Optional integrations configure Opik tracing and expose links in the UI when available. Metrics and trace links depend on runtime/provider state and were not validated against live services during this inspection.

## Key package source files

- `src/crew_project/crew/run_crew.py` — crew construction, execution sequence, checkpoint/resume, metrics, and evaluator invocation.
- `src/crew_project/agents/first_agent.py` through `fourth_agent.py` — primary task/agent factories.
- `src/crew_project/agents/evaluator_agent.py` — optional post-run review and refinement.
- `src/crew_project/crew/config/agents.yaml` and `tasks.yaml` — agent descriptions and task prompts.
- `src/crew_project/crew/tools/second_agent_tools.py` and `third_agent_tools.py` — search and scraping tools.
- `src/crew_project/core/paths.py` — persistent artifact paths.
- `src/crew_project/ui/logic.py` and `ui/app.py` — Gradio run coordination and interface wiring.
- Repository-root `main.py` — visible in the screenshot, not yet reviewed.
