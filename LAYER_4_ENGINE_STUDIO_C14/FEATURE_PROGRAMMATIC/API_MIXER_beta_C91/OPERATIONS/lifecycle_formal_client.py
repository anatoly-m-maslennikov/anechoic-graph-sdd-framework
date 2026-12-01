"""Ask the C75 Runtime to check a candidate before applying its write."""

import json
import subprocess
import sys


_MODULE = "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.formal_runtime"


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
            [sys.executable, "-m", _MODULE],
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
