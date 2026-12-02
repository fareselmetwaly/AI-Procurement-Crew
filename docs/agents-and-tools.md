# Agents and tools

Agent names and task prompts are configured in `crew/config/agents.yaml` and `crew/config/tasks.yaml`. Runtime agent/task objects are built in the corresponding files under `agents/` and assembled by `crew/run_crew.py`.

## Primary sequential agents

| Stage | Agent | Responsibility | Tool / input | Output |
|---|---|---|---|---|
| 1 | Search Queries Agent | Propose targeted, localized product-search queries based on the procurement request. | Request context; no external tool is attached. | `SearchQueriesJSON`, written to `step1_suggested_search_queries.json`. |
| 2 | Search Engine Agent | Search for candidate product pages based on the queries and request constraints. | `search_engine_tool`, which calls Tavily for each query and returns up to five compact results per call. | `AllSearchResults`, written to `step2_search_results.json`. |
| 3 | Web Scraping Agent | Extract structured details from candidate product pages and rank them against the request. | `web_scraping_tool`, which calls Firecrawl with a JSON schema for one extracted product per URL. | `ExtractedProducts`, written to `step3_result_product_details.json`. |
| 4 | Procurement Report Author Agent | Generate an executive HTML procurement report using preceding task results and request parameters. | Prior CrewAI task context; no separate report-generation API/tool is attached. | HTML written to `step_4_procurement_report.html`, then cleaned by `run_crew.py`. |

The crew is configured with `Process.sequential`; these four tasks are the primary workflow.

## Stage 1 — Search Queries Agent

The task prompt asks for up to the requested number of specific queries, localized to the target language, market and currency, and directed toward ecommerce product pages rather than blogs or review pages. Pydantic constrains the output to an object with a `queries` list; the query-count bounds are defined in `core/limits.py`.

## Stage 2 — Search Engine Agent and Tavily

`search_engine_tool(query)` checks the stop flag, calls `TavilyClient.search(query, max_results=5)`, and returns each result's title, URL, score, and a content excerpt. Tool warnings and errors are recorded. The task prompt asks the agent to prioritize requested stores, fresh listings, and results above `score_th`.

Important distinction: the Python tool shown in the archive passes only the query to Tavily. The store list and score threshold are prompt instructions, not an explicit domain filter or deterministic score filter in the tool implementation. Do not describe these as technically enforced filters without changing and validating the implementation.

## Stage 3 — Web Scraping Agent and Firecrawl

`web_scraping_tool(page_url)` checks the stop flag and calls Firecrawl's `scrape()` method with a JSON output format based on `SingleExtractedProduct.model_json_schema()`. It expects a structured extraction from the page; it does not parse HTML with a separately implemented BeautifulSoup/lxml parser in the inspected code. On an empty result, exception, or timeout, it returns an error directive telling the agent not to invent product facts and to try another URL.

The extraction schema covers the source page URL, product title and URL, image URL, current/original price, discount, specifications, recommendation rank, and recommendation notes. The stage-level `ExtractedProducts` schema wraps these in a `products` list.

## Stage 4 — Procurement Report Author Agent

The task prompt requires raw HTML, with language and text direction based on the request language. It requests an executive summary, scope, methodology, findings/price comparison, analysis, ranked recommendations, conclusion, and appendices. It also instructs the model to use verified extracted products and disclose retrieval limitations. The prompt requests Bootstrap 5 via CDN. After the CrewAI task writes the file, `_clean_html_report()` removes Markdown fences or text outside the HTML document where possible.

The report is model-generated HTML; the project code does not show a deterministic report template engine. The report's factual accuracy and rendering have not been tested against live product pages.

## Optional evaluator and optimizer

`run_evaluator_loop()` is called after the four primary tasks only when enabled. It builds:

- A **Procurement Report Quality Evaluator**, which returns an `approved` boolean and feedback using a Pydantic schema.
- A **Procurement Report Optimizer**, which rewrites the HTML based on feedback when the report is not approved.

The loop is bounded by `max_iterations`. This is optional report QA, not a product-ranking stage and not an independent external fact-checking source. The evaluator prompt checks several request constraints, but reviewers should still verify prices, stock, delivery terms, and recommendations against cited store pages.

## Error handling and observability

Search and scrape tools record success, warning, or error events through `crew/tools/tool_monitor.py`. Missing Tavily or Firecrawl credentials result in tool errors. The tasks include instructions to skip failed pages rather than fabricate their product facts. `run_crew.py` includes recorded warning/error events in the final metrics file.
