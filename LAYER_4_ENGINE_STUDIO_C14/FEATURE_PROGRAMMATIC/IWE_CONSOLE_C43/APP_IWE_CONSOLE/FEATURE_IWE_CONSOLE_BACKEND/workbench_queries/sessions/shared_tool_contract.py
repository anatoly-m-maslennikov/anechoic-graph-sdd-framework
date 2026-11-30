"""Native Tool contract validation and the shared public schema adapter."""

from __future__ import annotations

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

import hashlib
import json

from typing import Annotated, Any

from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    public_tool,
)


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class ToolContract:
    tool: Annotated[dict[str, Any], InstanceOf()]
    digest: str


def contract_digest(tool: dict[str, Any]) -> str:
    value = {
        "input_schema": tool["inputSchema"],
        "output_schema": tool.get("outputSchema"),
    }
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


__all__ = ["ToolContract", "contract_digest", "public_tool"]
