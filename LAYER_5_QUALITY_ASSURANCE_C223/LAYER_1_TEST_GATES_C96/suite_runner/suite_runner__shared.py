"""Dispatch Test Suite CLI phases and the release canary."""

import json
import sys

from ..functional_suite import valid_test_request
from .console_suite import run_console
from .studio_canary import run_studio_canary
from .suite_coverage import check as check_suite_coverage

__all__ = ["check_suite_coverage", "run_phase"]


def _run_image_tests(
    root, arguments, report, run_full_suite, image_suite, canary_options, image
):
    if any(
        value is not None for value in canary_options
    ) or not valid_test_request(
        "image", image, arguments.test_modules, arguments.required
    ):
        print(
            "Image-tests phase requires only an exact candidate image",
            file=sys.stderr,
        )
        return 1
    return run_full_suite(
        root,
        phase="image",
        candidate_image=image,
        report=report,
        **({"image_suite": image_suite} if image_suite != "full" else {}),
    )


def _dispatch_canary(
    root,
    arguments,
    report,
    run_full_suite,
    image_suite,
    canary_args,
    phase,
    image,
):
    if not all(canary_args) or not valid_test_request(
        "image", image, arguments.test_modules, arguments.required
    ):
        print(
            f"{phase.capitalize()} phase requires an exact candidate "
            "image and all canary arguments",
            file=sys.stderr,
        )
        return 1
    return _run_canary_phase(
        root, arguments, report, run_full_suite, image_suite
    )


def _suite_choices(arguments, phase):
    if getattr(arguments, "dev_canary_report", None) and phase != "canary":
        print("Dev E2E report requires the canary phase", file=sys.stderr)
        return None
    functional_suite = getattr(arguments, "functional_suite", "full")
    if functional_suite != "full" and phase != "functional":
        print(
            "Fast Functional suite requires the functional phase",
            file=sys.stderr,
        )
        return None
    image_suite = getattr(arguments, "image_suite", "full")
    if image_suite != "full" and phase not in (
        "image",
        "image-tests",
        "canary",
    ):
        print(
            "Fast image suite requires an image or canary phase",
            file=sys.stderr,
        )
        return None
    return functional_suite, image_suite


def _run_standard_phase(
    root, arguments, report, run_full_suite, phase, functional_suite
):
    if phase == "console":
        if arguments.test_modules is not None or arguments.required:
            print(
                "Console suite uses the package test commands", file=sys.stderr
            )
            return 1
        report["step"] = "console"
        return run_console(root)
    return run_full_suite(
        root,
        test_modules=tuple(arguments.test_modules)
        if arguments.test_modules is not None
        else None,
        phase=phase,
        required=arguments.required,
        report=report,
        **(
            {"beta_source_scope": True}
            if getattr(arguments, "beta_source_scope", False)
            else {}
        ),
        **(
            {"functional_suite": functional_suite}
            if functional_suite != "full"
            else {}
        ),
    )


def _run_dev_canary(root, arguments, report):
    if (
        arguments.candidate_image is not None
        or arguments.canary_package is not None
        or not arguments.canary_selection
        or not arguments.run_id
        or arguments.test_modules is not None
        or arguments.required
    ):
        print(
            "Dev E2E Canary requires a Project selection and run ID",
            file=sys.stderr,
        )
        return 1
    report.update(step="dev_canary", tools=[])
    try:
        project = (arguments.canary_project_root or root).resolve(strict=True)
        return run_studio_canary(
            {
                "operation": "dev-canary",
                "source": str(root),
                "project": str(project),
                "selection": json.loads(arguments.canary_selection),
                "run_id": arguments.run_id,
                "context": arguments.dev_canary_context,
            },
            report,
        )
    except Exception as error:
        report["error"] = str(error)
        print(f"Dev E2E Canary failed: {error}", file=sys.stderr)
        return 1


def run_phase(root, arguments, report, run_full_suite):
    phase = arguments.phase
    if getattr(arguments, "beta_source_scope", False) and (
        phase != "static" or arguments.test_modules is not None
    ):
        message = (
            "--beta-source-scope requires --phase static without --test-module"
        )
        report.update(step="selection", error=message)
        print(message, file=sys.stderr)
        return 1
    if phase in {
        "console",
        "dev-canary",
        "canary",
        "image",
        "image-tests",
        "e2e",
    }:
        message = "Current Studio test phases are disabled; use the explicit Programmatic Beta checks"
        report.update(step="selection", error=message)
        print(message, file=sys.stderr)
        return 1
    choices = _suite_choices(arguments, phase)
    if choices is None:
        return 1
    if phase == "dev-canary":
        return _run_dev_canary(root, arguments, report)
    functional_suite, image_suite = choices
    image = arguments.candidate_image
    canary_args = (
        arguments.canary_package,
        arguments.canary_selection,
        arguments.run_id,
    )
    canary_options = (*canary_args, arguments.canary_project_root)
    if phase == "image-tests":
        return _run_image_tests(
            root,
            arguments,
            report,
            run_full_suite,
            image_suite,
            canary_options,
            image,
        )
    if phase in ("image", "canary"):
        return _dispatch_canary(
            root,
            arguments,
            report,
            run_full_suite,
            image_suite,
            canary_args,
            phase,
            image,
        )
    if image is not None or any(value is not None for value in canary_options):
        print("Image arguments require the image phase", file=sys.stderr)
        return 1
    return _run_standard_phase(
        root, arguments, report, run_full_suite, phase, functional_suite
    )


def _run_canary_phase(
    root, arguments, report, run_full_suite, image_suite="full"
):
    try:
        selection = json.loads(arguments.canary_selection)
        canary_root = (arguments.canary_project_root or root).resolve(
            strict=True
        )
        if not canary_root.is_dir():
            raise ValueError(
                f"canary Project root is not a directory: {canary_root}"
            )
    except (OSError, TypeError, ValueError) as error:
        report["error"] = str(error)
        print(f"Invalid canary input: {error}", file=sys.stderr)
        return 1
    report["canary_project_root"] = str(canary_root)
    if arguments.phase == "image":
        status = run_full_suite(
            root,
            phase="image",
            candidate_image=arguments.candidate_image,
            report=report,
            **({"image_suite": image_suite} if image_suite != "full" else {}),
        )
    else:
        status = run_full_suite(root, phase="canary", report=report)
    if status:
        return status
    return _verify_canary(
        canary_root, arguments, report, selection, image_suite, source=root
    )


def _verify_canary(
    canary_root, arguments, report, selection, image_suite, *, source
):
    report["step"] = "canary"
    skip_archives = arguments.phase == "canary" or image_suite == "fast"
    report["archive_scope"] = "fixture" if skip_archives else "full"
    try:
        path = getattr(arguments, "dev_canary_report", None)
        status = run_studio_canary(
            {
                "operation": "canary",
                "project": str(canary_root),
                "package": str(arguments.canary_package),
                "image": arguments.candidate_image,
                "run_id": arguments.run_id,
                "selection": selection,
                "skip_archives": skip_archives,
                "dev_report": (str(source), str(path)) if path else None,
            },
            report,
        )
        if status:
            print(f"Canary failed: {report.get('error')}", file=sys.stderr)
            return status
    except Exception as error:
        report["error"] = str(error)
        print(f"Canary failed: {error}", file=sys.stderr)
        return 1
    report["startup"] = "incremental" if path else "cold"
    print(f"ANECHOIC_CANARY_ENDPOINT {report['canary_endpoint']}")
    return 0
