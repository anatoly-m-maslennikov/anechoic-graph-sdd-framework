"""Schedule source test modules and parse the suite command line."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys


def run_modules(
    root: Path,
    modules: list[Path],
    environment: dict,
    modules_report: list,
    run_module,
    docker_module,
    record_modules,
) -> int:
    browser = next(
        (
            module
            for module in modules
            if module.name == "test_native_import_graph_docker_e2e.py"
            and docker_module(root, module)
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
            failed, tests, skipped = _schedule_batches(
                root,
                modules,
                environment,
                modules_report,
                browser,
                ordinary,
                docker,
                run_module,
                docker_module,
                record_modules,
            )
        except KeyboardInterrupt:
            for executor in (ordinary, docker):
                executor.shutdown(wait=False, cancel_futures=True)
            raise
    return _report_results(modules, failed, tests, skipped)


def _report_results(modules, failed, tests, skipped):
    if failed:
        print("Failed test modules: " + ", ".join(failed), file=sys.stderr)
    print(
        f"Modules: {len(modules)}; tests run: {tests}; skipped: {skipped}; "
        f"failed modules: {len(failed)}"
    )
    return int(bool(failed))


def _schedule_batches(
    root,
    modules,
    environment,
    modules_report,
    browser,
    ordinary,
    docker,
    run_module,
    docker_module,
    record_modules,
):
    failed, tests, skipped = [], 0, 0
    if browser in modules:
        first = {
            docker.submit(run_module, root, browser, environment): browser
        }
        failed, tests, skipped = record_modules(root, first, modules_report)
    pending = {
        (docker if docker_module(root, module) else ordinary).submit(
            run_module, root, module, environment
        ): module
        for module in modules
        if module != browser
    }
    other_failed, other_tests, other_skipped = record_modules(
        root, pending, modules_report
    )
    failed.extend(other_failed)
    tests += other_tests
    skipped += other_skipped
    return failed, tests, skipped


def _finish_selection(
    root,
    modules,
    candidate_image,
    image_mode,
    phase,
    test_modules,
    host_gate,
    image_suite,
    report,
    run_selected_modules,
):
    scope = phase if test_modules is None else "focused"
    if test_modules is not None:
        selection = ", ".join(test_modules)
    elif host_gate or image_suite == "fast":
        selection = ", ".join(
            module.relative_to(root).as_posix() for module in modules
        )
    else:
        selection = (
            "all discovered modules" if phase == "full" else f"{phase} modules"
        )
    print(f"Test scope: {scope}; selected modules: {selection}")
    report["selected_modules"] = len(modules)
    if not modules:
        if phase == "static":
            return 0
        print("No source test modules found", file=sys.stderr)
        return 1
    return run_selected_modules(
        root,
        modules,
        candidate_image,
        image_mode,
        required=host_gate or phase in ("image", "e2e"),
        report=report,
    )


def _valid_suite_request(
    phase,
    candidate_image,
    test_modules,
    required,
    functional_suite,
    image_suite,
    valid_test_request,
):
    return not (
        functional_suite not in ("full", "fast")
        or functional_suite == "fast"
        and phase != "functional"
        or image_suite not in ("full", "fast")
        or image_suite == "fast"
        and phase != "image"
        or not valid_test_request(
            phase, candidate_image, test_modules, required
        )
    )


def _suite_initial_checks(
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
):
    if not _valid_suite_request(
        phase,
        candidate_image,
        test_modules,
        required,
        functional_suite,
        image_suite,
        valid_test_request,
    ):
        print(
            "Invalid test phase or candidate image selection", file=sys.stderr
        )
        return 1
    if phase == "preflight":
        return run_preflight(root, report)
    if phase in ("full", "static") and test_modules is None:
        report["step"] = "static_checks"
        status = _run_static_checks(root)
        if status:
            return status
    return None


def _suite_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Run every source test module in a fresh interpreter; "
            "report skips honestly."
        )
    )
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--test-module", action="append", dest="test_modules", metavar="PATH"
    )
    parser.add_argument(
        "--phase",
        default="unit",
        choices=(
            "preflight",
            "static",
            "functional",
            "unit",
            "image",
            "image-tests",
            "canary",
        ),
    )
    parser.add_argument(
        "--functional-suite", choices=("full", "fast"), default="full"
    )
    parser.add_argument(
        "--image-suite", choices=("full", "fast"), default="full"
    )
    parser.add_argument(
        "--required",
        action="store_true",
        help="run the configured required host selection with the unit phase",
    )
    parser.add_argument("--candidate-image")
    parser.add_argument("--canary-package", type=Path)
    parser.add_argument("--canary-project-root", type=Path)
    parser.add_argument("--canary-selection")
    parser.add_argument("--run-id")
    return parser


def suite_main(run_full_suite, run_phase, suite_report) -> int:
    arguments = _suite_parser().parse_args()
    root = arguments.project_root.resolve(strict=True)
    with suite_report(root, arguments) as report:
        report["exit_code"] = run_phase(
            root, arguments, report, run_full_suite
        )
        return report["exit_code"]
