# Data contracts

The shared request model is `ProcurementRequest` in `api/schemas.py`. The Gradio interface validates through this model in `ui/logic.py`; the FastAPI route uses the same schema. Agent outputs are modeled by Pydantic classes in `validation/` and attached to CrewAI tasks as structured outputs.

## Procurement request

### Required fields

| Field | Type | Notes |
|---|---|---|
| `company_name` | string | Required; whitespace is stripped. |
| `product_name` | string | Required; whitespace is stripped. |
| `websites_list` | list of strings or newline-separated string | At least one non-empty site is required. The UI accepts one website per line. |
| `country_name` | string | Required; whitespace is stripped. |

### Optional fields and defaults

| Field | Type | Default / validation |
|---|---|---|
| `about_company` | string | `""` |
| `purchase_strategy` | string | `"Value for price"` |
| `budget` | number or null | `null`; negative values are rejected and `0` is normalized to null. |
| `quantity` | integer | `1`; must be at least 1. |
| `currency` | string | `"EGP"` |
| `extra_requirements` | string | `""` |
| `important_specs` | string | `""` |
| `language` | string | `"English"` |
| `no_keywords` | integer | `10`; bounded by `MIN_SEARCH_QUERIES` and `MAX_SEARCH_QUERIES` in `core/limits.py`. |
| `score_th` | number | `0.10`; must be between 0 and 1. Passed to task context as a prompt criterion. |
| `top_recommendations_no` | integer | `10`; bounded by constants in `core/limits.py`. |
| `exclude_israeli_supported` | boolean | `true`; translated into prompt wording. |
| `use_evaluator` | boolean | `false` |
| `max_iterations` | integer | `2`; bounded by constants in `core/limits.py`; set to zero in the run config when evaluator use is disabled. |

`to_run_config()` adds `current_date` in `YYYY-MM-DD` form and a generated `run_id`. UI JSON import/export uses the same request contract. Strategy, currency and language dropdown choices are additionally listed in `ui/config.py`; the Pydantic API model itself does not restrict these fields to those UI choices.

## Stage 1 — Search query output

Model: `SearchQueriesJSON` in `validation/first_agent_val.py`.

```json
{
  "queries": ["specific localized product search query"]
}
```

The list has minimum and maximum lengths from `core/limits.py`.

## Stage 2 — Search results output

Models: `SingleSearchResult` and `AllSearchResults` in `validation/second_agent_val.py`.

```json
{
  "results": [
    {
      "title": "Listing title",
      "url": "https://store.example/product",
      "content": "Search-result excerpt",
      "score": 0.85,
      "search_query": "query used"
    }
  ]
}
```

The tool response for an individual query contains a query and a list of compact Tavily result dictionaries. The task output schema consolidates results into the `results` list above.

## Stage 3 — Product extraction output

Models: `ProductSpecification`, `SingleExtractedProduct`, and `ExtractedProducts` in `validation/third_agent_val.py`.

```json
{
  "products": [
    {
      "page_url": "https://store.example/product-page",
      "product_title": "Product title",
      "product_url": "https://store.example/product",
      "product_image_url": "https://store.example/image.jpg",
      "product_current_price": "12,500 EGP",
      "product_original_price": 15000.0,
      "product_discount_percentage": 16.7,
      "product_specs": [
        {"specification_name": "Warranty", "specification_value": "2 years"}
      ],
      "agent_recommendation_rank": 4,
      "agent_recommendation_notes": ["Meets the requested specification"]
    }
  ]
}
```

`product_original_price` and `product_discount_percentage` may be null. `product_current_price` is a string in the schema. The schema description requests one to five key specifications; consumers should check actual generated data rather than assuming every run satisfies semantic instructions.

## Stage 4 — Report

The report is written as HTML to `data/ai-agent-output/step_4_procurement_report.html`. There is no separate Pydantic report model. The prompt asks for a raw HTML document, language/direction metadata, cited product links, price comparison, analysis and recommendations. The runtime cleaner strips code fences or surrounding content when detected.

## Metrics output

`step5_metrics.json` is written by `run_crew.py`. The payload includes:

- `run_id`, timestamp, and status.
- `warnings_count`, `warnings`, and `tool_events`.
- `totals`: duration, prompt/completion/total tokens, and successful LLM request count.
- `agents`: task step, agent name, duration, token counts, and LLM call count as observed by CrewAI task callbacks.

Metrics depend on what the configured model/runtime reports; treat zero or missing token counts as unavailable measurements, not proof that no model call occurred.
