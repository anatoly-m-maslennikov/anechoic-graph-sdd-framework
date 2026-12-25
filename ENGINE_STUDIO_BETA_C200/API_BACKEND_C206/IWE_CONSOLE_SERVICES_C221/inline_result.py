"""C221: deliver one complete JSON matrix without a retained Result."""

import json

MAX_INLINE_BYTES = 256 * 1024


class InlineResultUnavailable(ValueError):
    """The complete result cannot be represented in the inline reply."""


def inline_result(query_id, native_rows):
    """Format C209's verified column names and rows, or refuse the whole reply."""
    names, rows = native_rows["column_names"], native_rows["rows"]
    columns = [
        {
            "name": name,
            "type": "unknown",
            "has_values": any(row[index] is not None for row in rows),
        }
        for index, name in enumerate(names)
    ]
    count = len(rows)
    result = {
        "query_id": query_id,
        "columns": columns,
        "column_count": len(columns),
        "rows": rows,
        "row_count": count,
        "source_row_count": count,
        "offset": 0,
        "page_size": max(1, count),
        "has_more": False,
    }
    try:
        encoded = json.dumps(
            result, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8")
    except (ValueError, TypeError) as error:
        raise InlineResultUnavailable(
            "Query result is not representable as JSON"
        ) from error
    if len(encoded) > MAX_INLINE_BYTES:
        raise InlineResultUnavailable(
            "Query result exceeds the inline reply limit"
        )
    return result
