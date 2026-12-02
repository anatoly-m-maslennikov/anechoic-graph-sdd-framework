"""Group rows for query result pages."""

from typing import Any

from .result_values import group_key


def _groups(column, shaped_rows, rows):
    groups: list[dict[str, Any]] = []
    seen: set[str] = set()
    for values, raw in zip(shaped_rows, rows, strict=True):
        value = values[column]
        key = group_key(value)
        if key not in seen:
            seen.add(key)
            groups.append({"value": value, "count": raw[-1]})
    return groups
