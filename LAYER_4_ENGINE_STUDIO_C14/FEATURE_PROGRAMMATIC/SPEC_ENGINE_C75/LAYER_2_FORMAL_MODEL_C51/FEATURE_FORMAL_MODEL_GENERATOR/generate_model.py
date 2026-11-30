"""Generate Python classes from the Current ANECHOIC_MODEL Declarations."""

import argparse
from pathlib import Path
import sys

PROGRAMMATIC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (  # noqa: E402
    JsonLineClient,
)

_LEGACY_IO = (
    "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.PROJECT_SUPPORT.PROJECT_SELECTION."
    "legacy_model_io"
)


def _legacy_request(request):
    client = JsonLineClient(_LEGACY_IO, name="Legacy Model IO")
    try:
        response = client.request(request)
    finally:
        client.close()
    if not isinstance(response, dict):
        raise RuntimeError("Invalid legacy Model response")
    if set(response) == {"error"} and isinstance(response["error"], str):
        raise ValueError(response["error"])
    if set(response) != {"result"}:
        raise RuntimeError("Invalid legacy Model response")
    result = response["result"]
    if request["operation"] == "write":
        if result is not None:
            raise RuntimeError("Invalid legacy Model response")
    elif (
        not isinstance(result, dict)
        or set(result) != {"root", "control_root", "authority_paths"}
        or not isinstance(result["root"], str)
        or not isinstance(result["control_root"], str)
        or not isinstance(result["authority_paths"], list)
        or any(not isinstance(path, str) for path in result["authority_paths"])
    ):
        raise RuntimeError("Invalid legacy Model response")
    return result


# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (  # noqa: E402
    read_current_model_carriers,
)
# fmt: on
# fmt: off
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.\
    FEATURE_FORMAL_MODEL_GENERATOR.assembly.model_class_assembly import (  # noqa: E402
        build_model_class_source,
    )
# fmt: on


def build_project_model(project_root: Path) -> str:
    selection = _legacy_request(
        {
            "operation": "select",
            "project_root": str(project_root.expanduser().absolute()),
        }
    )
    authority = {
        Path(selection["root"]) / path for path in selection["authority_paths"]
    }
    carriers = read_current_model_carriers(
        Path(selection["control_root"]),
        Path(selection["root"]),
        include_source=lambda path: path.parent.parent in authority,
    )
    return build_model_class_source(carriers)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        source = build_project_model(args.project_root)
        _legacy_request(
            {
                "operation": "write",
                "path": str(args.output.absolute()),
                "source": source,
            }
        )
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        print(f"Cannot build Model: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
