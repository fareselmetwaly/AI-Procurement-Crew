# validation by pydantic
from pydantic import BaseModel,Field
from typing import List
from crew_project.core.limits import MAX_SEARCH_QUERIES, MIN_SEARCH_QUERIES


class SearchQueriesJSON(BaseModel):
    queries: List[str] = Field(
        ...,
        title="Suggested search queries to be passed to the search engine",
        min_length=MIN_SEARCH_QUERIES,
        max_length=MAX_SEARCH_QUERIES,
    )
