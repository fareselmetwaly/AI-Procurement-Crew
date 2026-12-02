# Setup and configuration

## What is and is not verified

The code archive supplied for inspection contains the Python package and YAML configuration but omits the repository-root files visible in the later screenshot: `main.py`, `pyproject.toml`, `requirements.txt`, `uv.lock`, `.python-version`, and an environment-example file. The screenshot confirms these entries exist in the user's full repository, but their contents were not supplied or reviewed. Therefore, their dependency declarations, intended Python version, startup command, and launcher behavior remain unverified. No install or run command is invented here.

The source package has a Gradio `Blocks` definition in `ui/app.py` and a FastAPI router definition in `api/routes.py`. The reviewed archive does not show how the root `main.py` assembles or launches these components. Review that entrypoint and the project manifests before adding verified setup commands to this guide.

## Repository layout context

The screenshot shows a `src/` directory, and `core/paths.py` contains logic to support a `src/crew_project/` package layout. The source files in the archive were extracted as `crew_project/` without the surrounding root layout. The screenshot also shows `assets/` and `data/`, but their contents were not included in the source archive. Do not infer their exact purpose or contents from folder names alone; the source does define generated procurement outputs under `data/ai-agent-output/`.

## Configuration files inspected in the archive

- `src/crew_project/crew/config/agents.yaml` — primary agent roles, goals, and backstories.
- `src/crew_project/crew/config/tasks.yaml` — prompt instructions, output expectations, and report structure.
- `src/crew_project/crew/config/models.yaml` — named LLM and embedder profiles, role assignments, and the selected embedder profile.
- `.env` at the project root — runtime credentials/settings read by `core/configurations.py`; the screenshot shows a root `.env`, but its contents were not reviewed and must be treated as sensitive.
- `.env.example` — an example file appears in the screenshot; contents were not reviewed. Confirm that it contains placeholders only and no real secrets.

`core/models.py` implements a `ModelRegistry` for role-specific LLMs and embedder profiles. The registry stores environment-variable *names* for credentials, rather than key values. `run_crew.py` attempts to load role-specific profiles and falls back to the legacy configuration if registry loading/building fails.

## Environment variables observed in source

| Variable | Used for | Status in code |
|---|---|---|
| `LLM_MODEL_NAME` | Base/legacy LLM model selection | Defaults to `deepseek-v4-flash` in source. A valid provider/model credential is still needed for live calls. |
| `LLM_BASE_URL` | Optional OpenAI-compatible model endpoint | Has a source default; may be blank for native-provider names. |
| `LLM_TEMPERATURE` | LLM sampling setting | Defaults to `0`. |
| `LLM_MAX_TOKENS` | LLM output limit | Defaults to `4096`. |
| `GROQ_API_KEY` | Legacy primary LLM key; used as the default profile's `api_key_env` name | Despite the variable name, the UI labels it as the primary model-provider key. Match the variable/profile to the selected provider. |
| `TAVILY_API_KEY` | Tavily search client | Required for successful Tavily search calls. |
| `FIRECRAWL_API_KEY` | Firecrawl scraping client | Required for successful Firecrawl scraping calls. |
| `GEMINI_API_KEY` | Optional Gemini embedder configuration | Without it, the configured embedder is not built and company context is inserted into the first task prompt instead. |
| `OPIK_API_KEY` | Optional Opik tracing | Tracing setup is attempted when present. |
| `OPIK_PROJECT_NAME` | Opik project name | Defaults to `crew_project`. |

The profiles in `crew/config/models.yaml` can use a different `api_key_env` for each named profile. The required credential therefore depends on the selected model/provider configuration. Do not paste real keys into source code, YAML, documentation, or issue reports.

## Runtime configuration UI

The Gradio Configuration tab exposes model name/base URL, temperature, token limit, API-key fields, Opik project, role-to-profile assignments, and a JSON profile editor. `save_runtime_settings()` writes the supplied settings to `.env`, reloads environment variables, reconstructs service clients, and reloads the profile registry. Protect access to this UI in any deployed environment: it accepts and persists credentials.

## External services

The source integrates with:

- **LLM provider via CrewAI** for agents, report writing, and optional evaluation.
- **Tavily** for web search.
- **Firecrawl** for product-page extraction.
- **Gemini embeddings** optionally for CrewAI knowledge context.
- **Opik** optionally for tracing.

Provider accounts, quotas, supported regions, and current pricing are external to this code archive and have not been checked as part of the source inspection.

## Secret and data handling checklist

1. Keep `.env` out of version control; review the existing `.gitignore` and confirm it excludes the real `.env` file.
2. Review `.env.example` and ensure it contains placeholder values only, never live credentials.
3. Restrict access to the Gradio settings page because it can write keys into `.env`.
4. Treat generated procurement requests, store results, reports, and metrics as potentially confidential company data.
5. Decide whether runtime output files belong in Git; by default, exclude generated outputs, `.venv/`, caches, `.crewai/`, `.crewai_storage/`, and temporary files where appropriate.
6. Review `main.py`, `pyproject.toml`, `requirements.txt`, and `uv.lock` to establish and test the supported startup and dependency workflow before documenting commands.
7. Document the approved host, bind address, authentication/access controls, and data-retention policy before deployment.
