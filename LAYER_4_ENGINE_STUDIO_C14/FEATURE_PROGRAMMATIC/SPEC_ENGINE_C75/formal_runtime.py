"""Verify exact formal source pins in the Spec Engine Runtime."""

import json
import sys

from .formal_operations._package__shared import (
    generate_framing_cases,
    prepare_workflow,
    verify_formal_chain,
)
from .LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_2_SPEC_READING_C83.\
    SPECIFICATION_MODEL_C85._package__shared import parse_contract  # fmt: skip
from .LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_4_SPEC_COMPARISON_C88.\
    _package__shared import manifest_tool_api  # fmt: skip


def _dispatch(request):
    if (
        not isinstance(request, dict)
        or set(request)
        != {
            "operation",
            "arguments",
        }
        or not isinstance(request["arguments"], dict)
    ):
        raise ValueError("Invalid formal verification request")
    operation, arguments = request["operation"], request["arguments"]
    if operation == "verify_formal_chain" and set(arguments) == {
        "root",
        "component_id",
        "manifest",
        "contract",
        "solution",
        "action",
        "lean",
    }:
        return verify_formal_chain(**arguments)
    if operation == "generate_framing_cases" and set(arguments) == {
        "root",
        "component_id",
        "manifest",
        "solution",
    }:
        return generate_framing_cases(**arguments)
    if operation == "read_http_contract" and set(arguments) == {
        "source",
        "api",
    }:
        claim = parse_contract(arguments["source"])
        observed, extra = manifest_tool_api(arguments["api"])
        return {
            "claim": claim,
            "observed": observed,
            "extra": extra,
        }
    if operation == "prepare_workflow" and set(arguments) == {
        "source",
        "action",
    }:
        return prepare_workflow(**arguments)
    if operation == "compile_static_structure" and set(arguments) == {"root"}:
        from .compile_project__pub import compile_static_structure

        return compile_static_structure(**arguments)
    if operation == "read_project_structure" and set(arguments) == {"root"}:
        from .compile_project__pub import read_project_structure

        return read_project_structure(**arguments)
    if operation == "audit_runtime_calls" and set(arguments) == {
        "components",
        "calls",
    }:
        from .LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__shared import (
            audit_runtime_calls,
        )

        return audit_runtime_calls(**arguments)
    if operation == "read_reviewed_status_authority" and set(arguments) == {
        "control_root",
        "model",
    }:
        from .formal_operations.reviewed_status_authority import (
            read_reviewed_status_authority,
        )

        return read_reviewed_status_authority(**arguments)
    if operation == "validate_lifecycle_candidate" and set(arguments) == {
        "model",
        "header",
        "content",
    }:
        from .formal_operations._package__shared import (
            validate_lifecycle_candidate,
        )

        return validate_lifecycle_candidate(**arguments)
    raise ValueError("Invalid formal verification request")


def main():
    for line in sys.stdin.buffer:
        try:
            reply = json.dumps({"result": _dispatch(json.loads(line))})
        except (
            ValueError,
            TypeError,
            KeyError,
            OSError,
            RuntimeError,
            AttributeError,
            SyntaxError,
        ) as error:
            reply = json.dumps({"error": str(error)})
        print(reply, flush=True)


if __name__ == "__main__":
    main()
