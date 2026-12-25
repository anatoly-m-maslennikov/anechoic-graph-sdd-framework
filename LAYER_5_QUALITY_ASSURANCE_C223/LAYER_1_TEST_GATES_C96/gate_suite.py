"""Run source test modules in fresh interpreters and report skips."""

from __future__ import annotations

import argparse as argparse
import json as json
import os
import subprocess as subprocess
import sys
import time as time
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import nullcontext
from pathlib import Path

from LAYER_1_TEST_GATES_C96.functional_suite import (
    MCP_TESTS as MCP_TESTS,
)
from LAYER_1_TEST_GATES_C96.functional_suite import (
    WORKBENCH as WORKBENCH,
)
from LAYER_1_TEST_GATES_C96.functional_suite import (
    _test_phase,
    select_phase_modules,
    valid_test_request,
)
from LAYER_1_TEST_GATES_C96.static_checks import (
    CODE_ROOTS as CODE_ROOTS,
)
from LAYER_1_TEST_GATES_C96.static_checks import (
    check as _run_static_checks,
)
from LAYER_1_TEST_GATES_C96.suite_runner.suite_report import (
    record_module,
    suite_report,
)

from . import (
    static_check_settings,
)
from . import (
    static_checks as static_checks,
)
from .language_checks.python_bytecode import (
    python_findings as python_findings,
)
from .language_checks.python_bytecode import (
    shell_findings as shell_findings,
)
from .language_checks.python_bytecode import (
    unsafe as unsafe,
)
from .language_checks.python_bytecode import (
    yaml_findings as yaml_findings,
)
from .source_inventory import (
    source_inventory__shared as source_comments,  # noqa: F401
)
from .suite_runner import (
    suite_images as full_suite_docker,  # noqa: F401
)
from .suite_runner import suite_preflight as suite_preflight
from .suite_runner._suite_runner_inputs import (
    CHILD as CHILD,
)
from .suite_runner._suite_runner_inputs import (
    _module_command as _module_command,
)
from .suite_runner._suite_runner_inputs import (
    _module_environment as _module_environment,
)
from .suite_runner._suite_runner_inputs import (
    _report_scope as _report_scope,
)
from .suite_runner._suite_runner_inputs import (
    _suite_parser as _suite_parser,
)
from .suite_runner._suite_runner_inputs import (
    discover_test_modules as discover_test_modules,
)
from .suite_runner._suite_runner_module import (
    discover_selected as _discover_selected,
)
from .suite_runner._suite_runner_module import (
    finish_suite as _finish_suite,
)
from .suite_runner._suite_runner_module import (
    run_module as _run_module,
)
from .suite_runner._suite_runner_module import (
    schedule_modules as _schedule_modules,
)
from .suite_runner.suite_images import (
    APP as APP,
)
from .suite_runner.suite_images import (
    IMAGE_DEADLINES as IMAGE_DEADLINES,
)
from .suite_runner.suite_images import (
    candidate_test_image,
    current_code_test_image,
)
from .suite_runner.suite_images import (
    image_deadline_mode as image_deadline_mode,
)
from .suite_runner.suite_preflight import run_preflight
from .suite_runner.suite_runner__shared import run_phase

MODULE_TIMEOUT_SECONDS = 3600
RESULT_MARKER = "ANECHOIC_TEST_COUNTS "


def run_module(root: Path, module: Path, environment=None):
    """Run one isolated module and return its result and output."""
    return _run_module(sys.modules[__name__], root, module, environment)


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
        from .suite_runner.functional_history import select_fast

        return select_fast(root, modules, report)
    return modules


def _valid_phase_request(
    phase,
    candidate_image,
    test_modules,
    required,
    functional_suite,
    image_suite,
):
    if (
        functional_suite not in ("full", "fast")
        or functional_suite == "fast"
        and phase != "functional"
        or image_suite not in ("full", "fast")
        or image_suite == "fast"
        and phase != "image"
        or not valid_test_request(
            phase, candidate_image, test_modules, required
        )
    ):
        print(
            "Invalid test phase or candidate image selection", file=sys.stderr
        )
        return False
    return True


def _run_static_phase(root, report, studio_source_scope):
    report["step"] = "static_checks"
    with static_check_settings.collect(
        report.setdefault("static_check_results", [])
    ):
        if studio_source_scope:
            report["static_source_scope"] = "studio"
            return _run_static_checks(root, studio_only=True)
        return _run_static_checks(root)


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
    studio_source_scope: bool = False,
) -> int:
    """Run a source phase and retain legacy Python phase names."""
    report = {} if report is None else report
    if studio_source_scope and (phase != "static" or test_modules is not None):
        print(
            "Beta source scope requires the unfiltered Static phase",
            file=sys.stderr,
        )
        return 1
    request = (phase, candidate_image, test_modules, required)
    if not _valid_phase_request(*request, functional_suite, image_suite):
        return 1
    if phase == "preflight":
        return run_preflight(root, report)
    static_tests = "error"
    if phase in ("full", "static") and test_modules is None:
        status = _run_static_phase(root, report, studio_source_scope)
        if status:
            return status
        if phase == "static":
            modes = static_check_settings.load(root) or {}
            static_tests = modes.get("static_tests", "error")
            report["static_test_severity"] = static_tests
            if static_tests == "off":
                return 0
    host_gate = required or phase in ("functional", "canary")
    selection = (phase, test_modules, host_gate, functional_suite, image_suite)
    modules = _discover_selected(
        sys.modules[__name__], root, selection, report
    )
    if modules is None:
        return 1
    _report_scope(root, phase, test_modules, host_gate, image_suite, modules)
    return static_check_settings.run(
        "static_tests",
        static_tests,
        _finish_suite,
        sys.modules[__name__],
        root,
        modules,
        phase,
        host_gate,
        candidate_image,
        image_mode,
        report,
    )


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


def _output_text(output: str | bytes | None) -> str:
    return (
        output.decode("utf-8", errors="replace")
        if isinstance(output, bytes)
        else output or ""
    )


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


def _run_modules(
    root: Path, modules: list[Path], environment: dict, modules_report: list
) -> int:
    browser = next(
        (
            module
            for module in modules
            if module.name == "test_native_import_graph_docker_e2e.py"
            and _docker_module(root, module)
        ),
        None,
    )
    failed, tests, skipped = [], 0, 0
    host_workers = int(environment.get("ANECHOIC_TEST_FANOUT", "2"))
    image_workers = int(environment.get("ANECHOIC_TEST_IMAGE_FANOUT", "2"))
    if image_workers not in (2, 3):
        raise ValueError("ANECHOIC_TEST_IMAGE_FANOUT must be 2 or 3")
    with (
        ThreadPoolExecutor(max_workers=host_workers) as ordinary,
        ThreadPoolExecutor(max_workers=image_workers) as docker,
    ):
        try:
            failed, tests, skipped = _schedule_modules(
                sys.modules[__name__],
                root,
                modules,
                browser,
                environment,
                modules_report,
                ordinary,
                docker,
            )
        except KeyboardInterrupt:
            for executor in (ordinary, docker):
                executor.shutdown(wait=False, cancel_futures=True)
            raise
    if failed:
        print("Failed test modules: " + ", ".join(failed), file=sys.stderr)
    print(
        f"Modules: {len(modules)}; tests run: {tests}; "
        f"skipped: {skipped}; failed modules: {len(failed)}"
    )
    return int(bool(failed))


def main() -> int:
    parser = _suite_parser(__doc__)
    arguments = parser.parse_args()
    root = arguments.project_root.resolve(strict=True)
    with suite_report(root, arguments) as report:
        report["exit_code"] = run_phase(
            root, arguments, report, run_full_suite
        )
        return report["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
