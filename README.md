# AI-Powered Procurement Research & Decision Support System

An AI-assisted procurement research system designed to help companies compare product offers across online sources and prepare a structured report for management. The system is intended to reduce manual research effort while keeping the final purchasing decision under human control.

> **Implementation and inspection note:** This README uses the user's original business overview as its foundation and describes the repository layout visible in the supplied screenshot. The code archive shared for inspection contained only part of the project; `main.py`, `pyproject.toml`, `requirements.txt`, `uv.lock`, and the contents of `assets/` and the complete `data/` folder were not supplied for review. Accordingly, setup, launch, and deployment behavior are not asserted here. See [Setup and configuration](docs/configuration.md) and [Interfaces, limitations, and roadmap](docs/interfaces-limitations.md).

## Business Problem

When a company needs to purchase a product, identifying suitable options requires researching multiple websites and suppliers, collecting product information, verifying specifications, and comparing available offers.

Traditional procurement research often involves significant manual effort, fragmented information, and inconsistent data collection, making it difficult to evaluate alternatives efficiently and make well-informed purchasing decisions.

The main challenges include:

- **Time-consuming research:** Spending considerable time searching across multiple websites and suppliers.
- **Fragmented information:** Product details, prices, and specifications are scattered across different sources.
- **Manual data collection:** Gathering and organizing product information requires repetitive work.
- **Incomplete or inconsistent data:** Some product listings may lack essential information or contain unclear details.
- **Complex decision-making:** Comparing alternatives across multiple criteria makes it difficult to identify suitable purchasing options.

This project aims to automate procurement research and organize product information into a structured report that supports better purchasing decisions.

## Project Objectives

The primary objective is to transform scattered product information into structured insights that help businesses make informed procurement decisions. The system aims to:

1. **Automate procurement research** and reduce manual effort by searching for relevant products.
2. **Centralize product information** such as product details, specifications, prices, and supplier links.
3. **Improve information traceability** by retaining source-page links and identifying extraction failures or missing data where possible.
4. **Facilitate product evaluation** against the company's requirements and purchasing strategy.
5. **Generate a professional report** containing findings, comparisons, observations, and recommendations.
6. **Support human decision-making** without independently placing orders or making purchasing decisions.

**Decision ownership:** The system is intended to support research and recommendations. Management remains responsible for reviewing the evidence and deciding what action to take.

## Current Workflow in the Source

The primary workflow is configured as four sequential CrewAI agents:

```text
Purchase request
      ↓
1. Search Queries Agent — proposes search queries
      ↓
2. Search Engine Agent — searches with Tavily
      ↓
3. Web Scraping Agent — extracts structured product data with Firecrawl
      ↓
4. Procurement Report Author Agent — generates an HTML report
      ↓
Optional post-run Evaluator–Optimizer review loop
```

The optional Evaluator–Optimizer loop runs after the four primary stages. It checks the generated report against selected request constraints and can ask an optimizer agent to revise it for a bounded number of attempts. It is not a fifth primary stage.

For detailed flow and responsibilities, see [Architecture and execution flow](docs/architecture.md) and [Agents and tools](docs/agents-and-tools.md).

## Capabilities Present in the Inspected Source

The supplied source includes:

- **Purchase requirement input:** Product, company, country, target websites, budget, quantity, currency, specifications, and additional requirements.
- **AI-powered query generation:** The first agent produces a structured list of suggested search queries.
- **Web search integration:** The second agent can call Tavily and collect candidate results.
- **Product-page extraction:** The third agent can call Firecrawl to return product details using a structured schema.
- **Agent-based evaluation and ranking:** The scraping task asks the agent to rank candidates against the procurement request; the resulting rank and notes are model-generated and should be reviewed.
- **HTML report generation:** The fourth agent is prompted to create an executive-style HTML report, which the UI can preview and download.
- **Optional report review loop:** An evaluator and optimizer can inspect and revise the generated report when enabled.
- **Gradio interface:** Input, progress, report, observability, and configuration tabs; English/Arabic UI strings; theme toggle; and JSON input import/export.
- **Execution support:** Stop signaling, checkpoint-based resume, tool-event logging, token/duration metrics, and optional Opik/CrewAI tracing.

These capabilities are identified from the source files in the partial code archive. Live provider behavior, data accuracy, and end-to-end operation have not been verified in this documentation task.

## Planned or Not Yet Confirmed Capabilities

The following ideas appear in the original project vision but are not implemented or confirmed by the inspected source as complete features:

- **Human review and approval of search queries before searching.** The current flow is sequential and does not show an approval pause between agents.
- **Automatic discovery of additional websites.** The current request accepts target websites, but no separate source-discovery stage is evident.
- **Technically enforced website allowlisting.** Website names are supplied in task context, but the Tavily tool call does not pass a domain allowlist.
- **Deterministic minimum-score filtering.** A score threshold is included in prompt context; the tool implementation does not itself filter low-scoring results.
- **A separate section for incomplete or uncertain products.** The current output schema does not define a dedicated review queue for those candidates.
- **Evidence-backed brand/company exclusion using The Wall data.** The inspected code contains a prompt instruction/checkbox, but the shared archive does not show The Wall dataset or an independent verification integration.
- **Independent verification of live price, stock, delivery, or seller claims.** Extraction and recommendations depend on external services and model output.

These items can be documented as planned enhancements until they are implemented and tested. See [Interfaces, limitations, and roadmap](docs/interfaces-limitations.md).

## Expected Outcomes

The system aims to provide businesses with:

- Reduced time and manual effort spent on procurement research.
- More centralized product information from multiple sources.
- Better visibility into purchasing alternatives.
- Clearer comparisons against company requirements.
- Source-page links that help reviewers trace product listings.
- A report to support management review and purchasing decisions.

These are intended outcomes, not guarantees. Product availability, pricing, and source accuracy can change and should be checked before a purchase decision.

## Inputs and Outputs

Required request fields are `company_name`, `product_name`, `websites_list`, and `country_name`. Optional inputs include purchase strategy, budget, quantity, currency, product requirements, search language and query count, relevance threshold, number of products, the configured brand/origin instruction, and evaluator settings.

The inspected source defines intermediate query/search/product JSON outputs, a final HTML report, and a metrics JSON file under `data/ai-agent-output/`. The code archive did not include the complete `data/` contents, so the current contents of that directory have not been reviewed. See [Data contracts](docs/data-contracts.md).

## Documentation

The README is the business and project overview. Use the linked technical documents for implementation details:

- [Architecture and execution flow](docs/architecture.md) — components, sequential orchestration, persistence, and resume behavior.
- [Agents and tools](docs/agents-and-tools.md) — responsibilities, integrations, and structured outputs for each agent.
- [Data contracts](docs/data-contracts.md) — request fields, validation rules, intermediate data, report, and metrics.
- [Setup and configuration](docs/configuration.md) — configuration files, environment variables, model profiles, and secret handling.
- [Interfaces, limitations, and roadmap](docs/interfaces-limitations.md) — UI/API source, implementation boundaries, and prioritized follow-up work.

## Technical Snapshot

- **Orchestration:** CrewAI, configured to run the four primary tasks sequentially.
- **Search:** Tavily client integration.
- **Product extraction:** Firecrawl structured JSON extraction; a separate HTML parser implementation was not found in the inspected source.
- **Report:** LLM-generated HTML, cleaned by project code after task output.
- **Validation:** Pydantic request and agent-output schemas.
- **UI:** Gradio.
- **Optional tracing/embeddings:** Opik and Gemini embeddings, when configured.

## Repository Structure

The screenshot of the repository root shows the folders and files below. The source archive supplied for code review exposed the `crew_project` package files but did not include every root-level file or all folder contents. Comments describe roles only where the available source or filename provides evidence; the contents of unshared files remain unreviewed.

```text
repository-root/
├── assets/                   # Present in screenshot; contents not reviewed
├── data/                     # Present in screenshot; runtime path defined in source; contents not fully reviewed
├── src/
│   └── crew_project/         # Package layout supported by core/paths.py
│       ├── agents/           # Agent/task factories and optional evaluator
│       ├── api/              # Request schemas and FastAPI router definition
│       ├── core/              # Paths, runtime configuration, profiles, metrics/tracing
│       ├── crew/
│       │   ├── config/        # Agent/task prompts and model profiles
│       │   ├── tools/         # Tavily, Firecrawl, stop signaling, and tool events
│       │   └── run_crew.py    # Sequential CrewAI orchestration
│       ├── ui/                # Gradio interface, tabs, rendering, and translations
│       └── validation/        # Pydantic output schemas for agent stages
├── main.py                   # Present in screenshot; contents/behavior not reviewed
├── pyproject.toml            # Present in screenshot; contents not reviewed
├── requirements.txt          # Present in screenshot; contents not reviewed
├── uv.lock                   # Present in screenshot; contents not reviewed
├── .python-version           # Present in screenshot; contents not reviewed
├── .env.example               # Environment example appears in screenshot; contents not reviewed
├── .gitignore                 # Present in screenshot; contents not reviewed
└── README.md                  # Project overview and documentation index
```

The screenshot also shows local or generated entries including `.venv/`, `.env`, `__pycache__/`, `.crewai/`, `.crewai_storage/`, and `.temp/`. Their contents were not supplied for inspection. In a typical repository, `.env` contains secrets and `.venv`/cache/runtime folders are machine-generated; confirm `.gitignore` excludes the appropriate files and do not commit credentials or private runtime data.

## Setup and Verification Status

The screenshot confirms that root-level files named `main.py`, `pyproject.toml`, `requirements.txt`, `uv.lock`, and an environment example exist in the full repository. Their contents were not included in the supplied code archive, so their dependency declarations, launcher behavior, and correct startup command have not yet been verified. The partial source archive alone did not include them. A syntax-only compile check of the Python files in that archive found no syntax errors; no dependency installation, unit tests, API integration, external search/scraping, or complete application run was performed.

Do not commit `.env`, API keys, generated procurement data, or runtime output files. See [Setup and configuration](docs/configuration.md) for credential and operational notes.
