"""Check authored code and state boundaries against the admitted Project Structure."""

import json
import os
import shutil
import subprocess
import sys
import tomllib
from argparse import ArgumentParser
from pathlib import Path

from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)

from .static_check_settings import _PATH

_ENGINE = Path(__file__).resolve().parents[2] / "LAYER_4_ENGINE_STUDIO_C14"
_COMPILER = "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.formal_runtime"
_REALIZATION = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IMPORT_GRAPH_C61.stg_projection__pub"
)


def _request(command, request, *, env=None):
    result = subprocess.run(
        [sys.executable, "-B", "-m", *command],
        cwd=_ENGINE,
        **({"env": env} if env is not None else {}),
        input=json.dumps(request) + "\n",
        stdout=subprocess.PIPE,
        text=True,
        timeout=runtime_timeout("work"),
        check=True,
    )
    try:
        response = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Invalid boundary analysis subprocess response"
        ) from error
    if not isinstance(response, dict) or not response.keys() & {
        "result",
        "error",
    }:
        raise ValueError("Missing boundary analysis subprocess result")
    if "error" in response:
        raise ValueError(response["error"])
    return response["result"]


def _analyze(
    root,
    import_component,
    check_state,
    require_state,
    check_calls,
    storage_import_owners=None,
    *,
    studio_inputs=None,
):
    if import_component == "C200" or studio_inputs is not None:
        if (
            import_component != "C200"
            or not studio_inputs
            or None in studio_inputs
        ):
            raise ValueError(
                "Studio Static requires --import-component C200, an admitted Model and "
                "its SHA-256, the frozen carrier digest map, and Static declarations"
            )
        inputs = _prepare_studio(root, studio_inputs)
        print(
            "ANECHOIC_STUDIO_BOUNDARY_INPUTS "
            + json.dumps(inputs["evidence"], sort_keys=True),
            file=sys.stderr,
        )
    else:
        inputs = _request(
            (_COMPILER,),
            {
                "operation": "compile_static_structure",
                "arguments": {"root": str(root)},
            },
        )
    request = {
        "operation": "lint",
        "control_root": inputs["control_root"],
        "structure": json.dumps(
            inputs["structure"], sort_keys=True, separators=(",", ":")
        )
        if "evidence" in inputs
        else json.dumps(inputs["structure"]),
        "config": inputs["config"],
        "import_component": import_component,
        "check_state": check_state,
        "require_state": require_state,
        "check_calls": check_calls,
    }
    if storage_import_owners is not None:
        request["storage_import_owners"] = storage_import_owners
    imports, state, *statuses = _request(
        (_REALIZATION, str(root)),
        request,
    )
    calls = statuses.pop(0) if check_calls else 0
    if inputs.get("incomplete"):
        imports = 2
    result = (imports, _report(state), calls)
    return (
        (*result, statuses[0]) if storage_import_owners is not None else result
    )


def _prepare_studio(root, inputs):
    framework = _ENGINE.parent
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(
            map(
                str,
                (
                    framework,
                    _ENGINE,
                    framework / "ENGINE_STUDIO_C200" / "PROCESSORS_C204",
                ),
            )
        ),
    }
    return _request(
        (
            "LAYER_5_QUALITY_ASSURANCE_C223.LAYER_1_TEST_GATES_C96.studio_boundary_inputs",
        ),
        {
            "root": str(root),
            "inputs": [
                str(value.absolute() if isinstance(value, Path) else value)
                for value in inputs
            ],
        },
        env=env,
    )


def _report(rows):
    failed = False
    unresolved = 0
    for (
        _,
        path,
        _,
        action,
        line,
        witness,
        status,
        dead_end,
        _,
        violations,
        _,
    ) in rows:
        unresolved += status == "unresolved"
        if status in ("unresolved", "unreachable"):
            continue
        if dead_end:
            print(
                f"{path}:{line}: silent state action {action} for {witness}",
                file=sys.stderr,
            )
            failed = True
        try:
            records = json.loads(violations)
        except (json.JSONDecodeError, TypeError) as error:
            raise ValueError(
                f"Invalid state boundary result for {path}"
            ) from error
        for violation in records:
            print(
                f"{path}:{violation['line']}: state {violation['kind']} "
                "denied in "
                f"{action} ({violation['name']})",
                file=sys.stderr,
            )
            failed = True
    if unresolved:
        print(f"state lint: {unresolved} unresolved cases", file=sys.stderr)
    return int(failed)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument(
        "--import-component",
        help="Check manifested imports for this Component",
    )
    parser.add_argument(
        "--studio-boundary-model",
        type=Path,
        help="Admitted C213 Model JSON input to C214",
    )
    parser.add_argument(
        "--studio-boundary-model-sha256",
        help="Expected SHA-256 of the admitted Model bytes",
    )
    parser.add_argument(
        "--studio-boundary-carriers",
        type=Path,
        help="Pinned Active checkout-relative carrier SHA-256 map",
    )
    parser.add_argument(
        "--studio-boundary-declarations",
        type=Path,
        help="Authored Studio Static-only JSON declarations inside the checkout",
    )
    parser.add_argument("--require-state", action="store_true")
    parser.add_argument(
        "--import-severity", choices=("warning", "error"), default="error"
    )
    parser.add_argument(
        "--state-severity",
        choices=("off", "warning", "error"),
        default="error",
    )
    parser.add_argument(
        "--call-severity", choices=("off", "warning", "error"), default="off"
    )
    parser.add_argument(
        "--storage-import-severity",
        choices=("off", "warning", "error"),
        default="off",
    )
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    return _run_lint(args)


def _studio_input_args(args):
    inputs = tuple(
        getattr(args, f"studio_boundary_{name}", None)
        for name in (
            "model",
            "model_sha256",
            "carriers",
            "declarations",
        )
    )
    if args.import_component == "C200" or any(
        value is not None for value in inputs
    ):
        return inputs
    return None


def _run_lint(args):
    if args.state_severity == "off":
        check_state = False
    else:
        check_state = shutil.which(os.getenv("LEAN_BIN") or "lean") is not None
    if not check_state and args.state_severity != "off":
        print(
            "state lint: Lean unavailable. Set LEAN_BIN or add lean to PATH.",
            file=sys.stderr,
        )
    missing_state = args.require_state and not check_state
    check_calls = args.call_severity != "off"
    check_storage = args.storage_import_severity != "off"
    studio_inputs = _studio_input_args(args)
    if (
        not check_state
        and not args.import_component
        and not check_calls
        and not check_storage
        and studio_inputs is None
    ):
        return 2 if missing_state else 0
    try:
        root = args.project_root.resolve(strict=True)
        owners = _storage_owners(root) if check_storage else None
        if studio_inputs is not None and args.import_severity != "error":
            raise ValueError(
                "Studio Static Code Access must check C200 at error severity"
            )
        result = _analyze(
            root,
            args.import_component,
            check_state,
            args.require_state,
            check_calls,
            **({"storage_import_owners": owners} if check_storage else {}),
            **(
                {"studio_inputs": studio_inputs}
                if studio_inputs is not None
                else {}
            ),
        )
        imports, state, calls, *storage_result = result
        if check_storage:
            (storage,) = storage_result
        else:
            storage = 0
    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:
        print(f"boundary lint: {error}", file=sys.stderr)
        return _finish_lint(args, 2, 2, missing_state, 2, 2)
    return _finish_lint(args, imports, state, missing_state, calls, storage)


def _storage_owners(root):
    try:
        with (root / _PATH).open("rb") as stream:
            owners = tomllib.load(stream).get("storage_import_owners", {})
    except FileNotFoundError:
        owners = {}
    if not isinstance(owners, dict) or owners.keys() - {
        "filesystem",
        "database",
    }:
        raise ValueError("invalid storage_import_owners table")
    result = {
        name: owners.get(name, []) for name in ("filesystem", "database")
    }
    if any(
        not isinstance(paths, list)
        or any(not isinstance(path, str) for path in paths)
        for paths in result.values()
    ):
        raise ValueError("storage_import_owners must contain path lists")
    return result


def _finish_lint(args, imports, state, missing_state, calls, storage=0):
    if args.report:
        outcomes = []
        if args.import_component:
            outcomes.append(("code_access", args.import_severity, imports))
        if args.call_severity != "off":
            outcomes.append(("call_boundaries", args.call_severity, calls))
        if args.state_severity != "off":
            outcomes.append(
                (
                    "state_boundaries",
                    args.state_severity,
                    2 if missing_state else state,
                )
            )
        if args.storage_import_severity != "off":
            outcomes.append(
                ("storage_imports", args.storage_import_severity, storage)
            )
        print("ANECHOIC_BOUNDARY_STATUS " + json.dumps(outcomes), flush=True)
    if missing_state or max(imports, state, calls, storage) > 1:
        return 2
    if imports and args.import_severity == "warning":
        print(
            "Static warning: Manifest Code Access reported findings",
            file=sys.stderr,
        )
    if state and args.state_severity == "warning":
        print("Static warning: state boundary findings", file=sys.stderr)
    return int(
        bool(
            (imports and args.import_severity == "error")
            or (state and args.state_severity == "error")
            or (calls and args.call_severity == "error")
            or (storage and args.storage_import_severity == "error")
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
