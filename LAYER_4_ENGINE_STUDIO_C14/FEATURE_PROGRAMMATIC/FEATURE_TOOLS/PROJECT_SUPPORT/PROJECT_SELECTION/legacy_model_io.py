"""Serve the legacy Model generator's Project selection and output writes."""

import json
from pathlib import Path
import sys

from .project_selection import resolve_project
from ...artifact_metadata import atomic_write


def main():
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line)
            if not isinstance(request, dict):
                raise ValueError("Invalid legacy Model request")
            if (
                set(request) == {"operation", "project_root"}
                and request["operation"] == "select"
                and isinstance(request["project_root"], str)
            ):
                selection = resolve_project(request["project_root"])
                result = {
                    "root": str(selection.root),
                    "control_root": str(selection.control_root),
                    "authority_paths": [
                        unit["authority_path"]
                        for unit in selection.structure["scope_units"]
                    ],
                }
            elif (
                set(request) == {"operation", "path", "source"}
                and request["operation"] == "write"
                and isinstance(request["path"], str)
                and isinstance(request["source"], str)
            ):
                atomic_write(
                    Path(request["path"]), request["source"], mode=0o644
                )
                result = None
            else:
                raise ValueError("Invalid legacy Model request")
            response = {"result": result}
        except (
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
            KeyError,
        ) as error:
            response = {"error": str(error)}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
