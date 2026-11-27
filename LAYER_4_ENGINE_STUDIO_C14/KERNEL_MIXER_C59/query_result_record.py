"""Record for a materialized query result."""

from typing import Any
from pydantic.dataclasses import dataclass


@dataclass(
    config={"strict": True, "extra": "forbid", "hide_input_in_errors": True}
)
class _Result:
    columns: list[dict[str, Any]]
    row_count: int
    sql: str
    stored_columns: tuple[str, ...]
    created_at: float
    table_name: str
    preview: int | None = None
    pinned: bool = False
    dependencies: frozenset[str] = frozenset()
    dependencies_unknown: bool = False
    released: bool = False
