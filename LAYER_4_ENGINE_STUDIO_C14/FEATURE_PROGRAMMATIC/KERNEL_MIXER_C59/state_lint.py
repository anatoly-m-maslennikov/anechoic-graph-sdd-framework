"""Check authored code and state boundaries against the admitted Project Structure."""

from argparse import ArgumentParser
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    discover_native_project,
    is_native_control_name,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    REALIZATION_PROJECTION_MODULE,
    request_realization,
)
from .MANIFEST_RUNTIME_C62.model_host_CS2.model_host_CS2__shared import (
    reviewed_native_model,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


_ENGINE = Path(__file__).resolve().parents[2]
_COMPILER = "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.compile_project__pub"


def _structure(selection):
    with TemporaryDirectory(prefix="anechoic-state-lint-") as stage:
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                _COMPILER,
                str(selection.root),
                selection.control_relative.as_posix(),
                selection.manifest_sha256,
                stage,
                "--build-model",
            ],
            cwd=_ENGINE,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            timeout=runtime_timeout("work"),
            check=True,
        )
        return result.stdout.decode("utf-8")


def _analyze(root, import_component, check_state, require_state, check_calls):
    model = reviewed_native_model()
    selection = discover_native_project(
        root, manifest_validator=lambda: model.validate_manifest
    )
    snapshot = _structure(selection)
    runtime = selection.parameters.get("runtime", {})
    config = runtime.get("iwe_console", runtime.get("workbench", {})).get(
        "import_graph", {}
    )
    if config is False:
        config = {}
    if not isinstance(config, dict):
        raise ValueError("import_graph must be a mapping or false")
    with closing(
        JsonLineClient(
            REALIZATION_PROJECTION_MODULE, str(root), name="Boundary lint"
        )
    ) as client:
        imports, state, *calls = request_realization(
            client,
            "lint",
            control_root=str(selection.control_root),
            structure=snapshot,
            config=config,
            import_component=import_component,
            check_state=check_state,
            require_state=require_state,
            check_calls=check_calls,
        )
    return imports, _report(state), calls[0] if check_calls else 0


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
        for violation in json.loads(violations):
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


def _has_manifest(root):
    directories = (
        path for path in root.iterdir() if is_native_control_name(path.name)
    )
    return any(
        path.is_dir()
        and next(path.glob("*-SPEC-PROJECT_MANIFEST--*.md"), None) is not None
        for path in (root, *directories)
    )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument(
        "--import-component",
        help="Check manifested imports for this Component",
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
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    return _run_lint(args)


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
    if not check_state and not args.import_component and not check_calls:
        return 2 if missing_state else 0
    try:
        root = args.project_root.resolve(strict=True)
        if not _has_manifest(root):
            print(
                "boundary lint: unresolved, Project Structure unavailable",
                file=sys.stderr,
            )
            return (
                2
                if args.import_component or args.require_state or check_calls
                else 0
            )
        imports, state, calls = _analyze(
            root,
            args.import_component,
            check_state,
            args.require_state,
            check_calls,
        )
    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:
        print(f"boundary lint: {error}", file=sys.stderr)
        return 2
    return _finish_lint(args, imports, state, missing_state, calls)


def _finish_lint(args, imports, state, missing_state, calls):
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
        print("ANECHOIC_BOUNDARY_STATUS " + json.dumps(outcomes), flush=True)
    if missing_state or imports > 1:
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
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
