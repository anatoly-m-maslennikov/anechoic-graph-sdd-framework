"""Check the Project's captured import occurrences over a private stream."""

import json
import sys
from types import SimpleNamespace

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.realization_ownership__pub import CodeAccessOwnership  # fmt: skip

from .code_access_check import check_code_access


def _findings(request):
    if not isinstance(request, dict) or set(request) != {
        "ownership",
        "paths",
        "occurrences",
    }:
        raise ValueError("Invalid Code Access request")
    paths, occurrences = request["paths"], request["occurrences"]
    if (
        not isinstance(paths, list)
        or not all(isinstance(path, str) for path in paths)
        or not isinstance(occurrences, list)
    ):
        raise ValueError("Invalid Code Access request")
    ownership = request["ownership"]
    if ownership is not None:
        ownership = CodeAccessOwnership(**ownership)
    return [
        (
            f"module:{problem.path}",
            problem.path,
            problem.line,
            problem.column,
            problem.written,
            problem.status,
            problem.reason,
        )
        for problem in check_code_access(
            ownership,
            paths,
            (SimpleNamespace(**item) for item in occurrences),
            include_entry_bypasses=True,
        )
    ]


def main():
    for line in sys.stdin.buffer:
        try:
            response = {"result": _findings(json.loads(line))}
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            response = {"error": str(error)}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
