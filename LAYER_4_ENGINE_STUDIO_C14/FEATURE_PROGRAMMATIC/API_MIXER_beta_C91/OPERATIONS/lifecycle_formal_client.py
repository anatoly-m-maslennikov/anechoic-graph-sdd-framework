"""Ask the C75 Runtime to check a candidate before applying its write."""

import json
import subprocess
import sys

from FEATURE_PROGRAMMATIC.runtime_contracts.model_runtime_client import (
    open_serialized_model_binding,
)


_MODULE = "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.formal_runtime"
_PROJECT_SPEC = {"axiom", "applicable_principle", "project_contract"}


def validate_candidate(model, header, content, *, timeout):
    request = json.dumps(
        {
            "operation": "validate_lifecycle_candidate",
            "arguments": {
                "model": model,
                "header": header,
                "content": content,
            },
        },
        default=str,
    )
    try:
        reply = subprocess.run(
            [sys.executable, "-B", "-m", _MODULE],
            input=request + "\n",
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
        )
        result = json.loads(reply.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise RuntimeError(
            "C75 candidate validation is unavailable"
        ) from error
    if "error" in result:
        raise ValueError(result["error"])
    if result != {"result": {"valid": True}}:
        raise RuntimeError("C75 did not confirm candidate validation")
    template = header["context"].get("template")
    if template in _PROJECT_SPEC and header["state"]["status"] != "draft":
        with open_serialized_model_binding(model) as binding:
            binding.validate_project_spec(
                template,
                header,
                header.get("container", {}).get("component"),
                content,
            )
