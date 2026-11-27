"""Run source test modules in fresh interpreters and report skips."""

from __future__ import annotations

from concurrent.futures import as_completed
from contextlib import nullcontext
import os
from pathlib import Path
import subprocess
import sys
import time

from . import (
    full_suite_docker as full_suite_docker,
    prune_private_tmp as prune_private_tmp,
    source_line_length as source_line_length,
    static_checks as static_checks,
)
from . import (
    source_comments as source_comments,
    suite_preflight as suite_preflight,
)
from .python_bytecode import (
    python_findings as python_findings,
    shell_findings as shell_findings,
    unsafe as unsafe,
    yaml_findings as yaml_findings,
)
from .source_sizes import (
    check_functions as check_functions,
    check_module as check_module,
    python_functions as python_functions,
    web_functions as web_functions,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.functional_suite import (
    MCP_TESTS as MCP_TESTS,
    WORKBENCH,
    _test_phase,
    select_phase_modules,
    valid_test_request,
)
from .full_suite_docker import (
    APP as APP,
    IMAGE_DEADLINES,
    candidate_test_image,
    current_code_test_image,
    image_deadline_mode as image_deadline_mode,
)
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.static_checks import (
    CODE_ROOTS,
    check as _run_static_checks,
)
from .suite_module_command import (
    CHILD as CHILD,
    RESULT_MARKER as RESULT_MARKER,
    _module_command,
    _module_environment,
    discover_test_modules as discover_test_modules,
    _module_result,
    _module_error,
    _output_text as _output_text,
)
from .suite_execution import _finish_selection, _suite_initial_checks
from .suite_execution import run_modules as _schedule_modules
from .suite_execution import suite_main as _suite_main
from .suite_cli import run_phase
from .suite_preflight import run_preflight
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.suite_report import (
    record_module,
    suite_report,
)

MODULE_TIMEOUT_SECONDS = 3600


def __getattr__(name: str):
    if name == "_release_canary":
        from . import _release_canary

        return _release_canary
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def run_module(
    root: Path, module: Path, environment=None
) -> tuple[bool, int, int, str, str, float, str | None]:
    """Return one isolated module result and its output."""
    started = time.monotonic()
    child = next(
        root / name
        for name in CODE_ROOTS
        if module.is_relative_to(root / name)
    )
    environment = _module_environment(
        child, environment, image_module=_docker_module(root, module)
    )
    environment["ANECHOIC_TEST_IMPORT_DIRS"] = os.pathsep.join(
        (
            str(module.parent),
            str(module.parent.parent),
            str(root / WORKBENCH / "FEATURE_IWE_CONSOLE_BACKEND"),
        )
    )
    required = environment.pop("ANECHOIC_FUNCTIONAL_REQUIRED", None) == "1"
    print(f"Test module START: {module.relative_to(root)}", flush=True)
    try:
        result = subprocess.run(
            _module_command(child, module, environment, required),
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
            timeout=None
            if environment.get(IMAGE_DEADLINES) == "0"
            else MODULE_TIMEOUT_SECONDS,
            env=environment,
        )
        return _module_result(result, started)
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        return _module_error(error, started)


def _docker_module(root: Path, module: Path) -> bool:
    return _test_phase(root, module) == "image"


def _discover_for_phase(
    root, phase, focused, host_gate, functional_suite, image_suite, report
):
    modules = select_phase_modules(
        root,
        discover_test_modules(root),
        phase,
        focused,
        host_gate,
        image_suite=image_suite,
    )
    if functional_suite == "fast":
        from .functional_history import select_fast

        return select_fast(root, modules, report)
    return modules


def run_full_suite(
    root: Path,
    test_modules: tuple[str, ...] | None = None,
    *,
    image_mode: str = "existing",
    phase: str = "full",
    candidate_image: str | None = None,
    required: bool = False,
    report: dict | None = None,
    functional_suite: str = "full",
    image_suite: str = "full",
) -> int:
    """Run a source phase, including legacy Python phase names."""
    report = {} if report is None else report
    status = _suite_initial_checks(
        root,
        test_modules,
        phase,
        candidate_image,
        required,
        report,
        functional_suite,
        image_suite,
        valid_test_request,
        run_preflight,
        _run_static_checks,
    )
    if status is not None:
        return status
    return _discover_and_run(
        root,
        test_modules,
        phase,
        candidate_image,
        required,
        report,
        functional_suite,
        image_suite,
        image_mode,
    )


def _discover_and_run(
    root,
    test_modules,
    phase,
    candidate_image,
    required,
    report,
    functional_suite,
    image_suite,
    image_mode,
):
    host_gate = required or phase in ("functional", "canary")
    modules = _safe_discovery(
        root,
        phase,
        test_modules,
        host_gate,
        functional_suite,
        image_suite,
        report,
    )
    if modules is None:
        return 1
    return _finish_selection(
        root,
        modules,
        candidate_image,
        image_mode,
        phase,
        test_modules,
        host_gate,
        image_suite,
        report,
        _run_selected_modules,
    )


def _safe_discovery(
    root,
    phase,
    test_modules,
    host_gate,
    functional_suite,
    image_suite,
    report,
):
    report["step"] = "discovery"
    try:
        modules = _discover_for_phase(
            root,
            phase,
            test_modules,
            host_gate,
            functional_suite,
            image_suite,
            report,
        )
    except (OSError, ValueError) as error:
        report["error"] = str(error)
        label = (
            "Test discovery failed"
            if isinstance(error, OSError)
            else "Invalid test selection"
        )
        print(f"{label}: {error}", file=sys.stderr)
        return None
    return modules


def _run_selected_modules(
    root, modules, candidate_image, image_mode, *, required, report
):
    report["step"] = "environment"
    integration = any(_docker_module(root, module) for module in modules)
    context = (
        candidate_test_image(root, candidate_image)
        if candidate_image is not None
        else current_code_test_image(
            root, use_packaged_assets=image_mode == "existing"
        )
        if integration
        else nullcontext({})
    )
    try:
        with context as additions:
            environment = {**os.environ, **additions}
            environment.setdefault(
                "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
                str(root / ".anechoic_tmp/workbench/extensions"),
            )
            if required:
                environment["ANECHOIC_FUNCTIONAL_REQUIRED"] = "1"
            else:
                environment.pop("ANECHOIC_FUNCTIONAL_REQUIRED", None)
            if integration:
                environment.pop("ANECHOIC_RELEASE_E2E_CONTEXT", None)
                environment.pop("ANECHOIC_CANDIDATE_IMAGE_DIGEST", None)
            report["step"] = "modules"
            return _run_modules(
                root, modules, environment, report.setdefault("modules", [])
            )
    except Exception as error:
        report["error"] = str(error)
        print(f"Required test environment failed: {error}", file=sys.stderr)
        return 1


def _record_modules(
    root: Path, pending: dict, modules_report: list
) -> tuple[list[str], int, int]:
    failed = []
    tests = skipped = 0
    for future in as_completed(pending):
        module = pending.pop(future)
        result = future.result()
        successful, count, skips, *_ = result
        record_module(
            modules_report, module.relative_to(root).as_posix(), result
        )
        tests += count
        skipped += skips
        if not successful:
            failed.append(module.relative_to(root).as_posix())
    return failed, tests, skipped


def _run_modules(root, modules, environment, modules_report):
    return _schedule_modules(
        root,
        modules,
        environment,
        modules_report,
        run_module,
        _docker_module,
        _record_modules,
    )


def main() -> int:
    return _suite_main(run_full_suite, run_phase, suite_report)


if __name__ == "__main__":
    raise SystemExit(main())
