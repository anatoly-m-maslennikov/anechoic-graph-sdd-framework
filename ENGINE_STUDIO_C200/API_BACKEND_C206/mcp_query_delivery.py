"""Private C206 delivery policy for correlated MCP query replies."""

import csv
import io
import json
from pathlib import Path

from ENGINE_STUDIO_C200.LIBRARIES.FILE_ADAPTER_C210.temporary_artifact__shared import (
    TemporaryArtifactError,
    write_utf8_artifact,
)

_INLINE_LIMIT = 4096
_RESULT_DIRECTORY = Path(".anechoic_tmp/query_results")


class QueryDeliveryError(RuntimeError):
    """A correlated query result cannot be delivered safely."""


def _compact(result):
    try:
        return json.dumps(
            result, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise QueryDeliveryError("invalid query matrix") from error


def _root(receipt, exchange, result):
    if (
        not isinstance(receipt, dict)
        or set(receipt) != {"root", "instance"}
        or not isinstance(receipt["root"], str)
        or not Path(receipt["root"]).is_absolute()
        or not isinstance(receipt["instance"], str)
        or not receipt["instance"]
        or not isinstance(result, dict)
        or result.get("query_id") != exchange
    ):
        raise QueryDeliveryError("untrusted query delivery receipt")
    return Path(receipt["root"])


def _csv(result):
    columns, rows = result.get("columns"), result.get("rows")
    if (
        not isinstance(columns, list)
        or not all(isinstance(column, dict) and isinstance(column.get("name"), str) for column in columns)
        or not isinstance(rows, list)
        or any(not isinstance(row, list) or len(row) != len(columns) for row in rows)
    ):
        raise QueryDeliveryError("invalid complete query matrix")
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, quoting=csv.QUOTE_NOTNULL, lineterminator="\r\n")
    writer.writerow([column["name"] for column in columns])
    for row in rows:
        writer.writerow(
            [
                json.dumps(value, ensure_ascii=False, separators=(",", ":"))
                if isinstance(value, (list, dict))
                else value
                for value in row
            ]
        )
    return stream.getvalue()


def deliver_mcp_result(exchange, result, receipt):
    """Return the complete matrix inline or its confirmed disposable CSV receipt."""
    root = _root(receipt, exchange, result)
    if len(_compact(result)) < _INLINE_LIMIT:
        return result
    try:
        receipt = write_utf8_artifact(
            root, _RESULT_DIRECTORY, ".csv", _csv(result)
        )
        path = receipt["path"]
        if (
            not isinstance(path, str)
            or not path.startswith(_RESULT_DIRECTORY.as_posix() + "/")
            or not path.endswith(".csv")
        ):
            raise ValueError("unexpected temporary artifact receipt")
    except (KeyError, TemporaryArtifactError, ValueError) as error:
        raise QueryDeliveryError("CSV result delivery failed") from error
    return {"result_file": {"path": path, "format": "csv"}}


def iwe_result(exchange, result):
    """IWE-facing path: verify correlation but retain the complete matrix unchanged."""
    if not isinstance(result, dict) or result.get("query_id") != exchange:
        raise QueryDeliveryError("uncorrelated query result")
    _compact(result)
    return result
