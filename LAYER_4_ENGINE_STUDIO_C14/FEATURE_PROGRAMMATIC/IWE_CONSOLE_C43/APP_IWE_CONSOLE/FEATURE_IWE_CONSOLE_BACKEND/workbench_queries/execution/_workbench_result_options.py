"""Validate Workbench Result delivery, format and preview options."""

from typing import Any

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    DELIVERY_MODES,
)


def result_options(
    arguments: dict[str, Any],
) -> tuple[int | None, str, str]:
    preview = arguments.get("preview")
    if preview is not None and (
        isinstance(preview, bool)
        or not isinstance(preview, int)
        or preview < 0
    ):
        raise ValueError("preview must be a non-negative integer")
    delivery = arguments.get("result_delivery", "file")
    if delivery not in DELIVERY_MODES:
        raise ValueError("result_delivery must be file, inline or auto")
    result_format = arguments.get("result_format", "json_matrix")
    if not isinstance(result_format, str) or result_format not in {
        "json_matrix",
        "csv",
        "toon",
    }:
        raise ValueError("result_format must be json_matrix, csv or toon")
    return preview, delivery, result_format
