"""Resolve Test Suite phase and module selections."""

import re
import tomllib
from pathlib import Path

from LAYER_1_TEST_GATES_C96.suite_config import (
    load_suite_config,
)

from .suite_runner.suite_images import APP

WORKBENCH = Path(
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE"
)
WORKBENCH_TESTS = WORKBENCH / (WORKBENCH.name + "__tests")
MCP_TESTS = APP / (APP.name + "__tests")
STUDIO_ROOTS = (
    Path("LAYER_4_ENGINE_STUDIO_C14"),
    Path("ENGINE_STUDIO_BETA_C200"),
)


def _studio_module(module):
    return any(Path(module).is_relative_to(root) for root in STUDIO_ROOTS)


HOST_MODULE_PHASES = ("static", "functional", "unit")


def host_module_candidates(root, discovered):
    """Studio has separate process gates, not a host Python module suite."""
    return [
        path
        for path in discovered
        if not _studio_module(path.relative_to(root))
    ]


def _test_phase(root: Path, module: Path) -> str:
    "Classify explicit phase folders beneath a canonical Component test package."
    parts = module.relative_to(root).parts
    for index in range(1, len(parts) - 1):
        if (
            parts[index] == parts[index - 1] + "__tests"
            and index + 1 < len(parts) - 1
        ):
            if parts[index + 1] in ("static", "unit", "functional", "image"):
                return parts[index + 1]
    if (
        module.is_relative_to(root / MCP_TESTS)
        or module.is_relative_to(root / WORKBENCH_TESTS)
    ) and (
        module.stem.endswith("_docker_e2e")
        or module.stem == "test_selected_query_mcp_e2e"
    ):
        return "image"
    return "unit"


def valid_test_request(phase, candidate_image, test_modules, required):
    return (
        phase
        in (
            "full",
            "preflight",
            "static",
            "unit",
            "functional",
            "e2e",
            "image",
            "canary",
        )
        and (phase in ("e2e", "image")) == (candidate_image is not None)
        and (
            candidate_image is None
            or isinstance(candidate_image, str)
            and re.fullmatch(r"sha256:[0-9a-f]{64}", candidate_image)
            is not None
        )
        and (test_modules is None or phase in ("full", "unit"))
        and (not required or phase == "unit" and test_modules is None)
    )


def _select_test_modules(
    root: Path, discovered: list[Path], selected: tuple[str, ...]
) -> list[Path]:
    if not isinstance(selected, tuple):
        raise ValueError("test-module selection must be a tuple")
    if not selected:
        raise ValueError("test-module selection is empty")
    if any(not isinstance(module, str) or not module for module in selected):
        raise ValueError("test-module selection contains an invalid path")
    if len(set(selected)) != len(selected):
        raise ValueError("test-module selection contains duplicates")
    available = {
        module.relative_to(root).as_posix(): module for module in discovered
    }
    missing = [module for module in selected if module not in available]
    if missing:
        raise ValueError(
            "test-module selection is not discovered: " + ", ".join(missing)
        )
    return [available[module] for module in selected]


def _required_unit_modules(root, discovered):
    try:
        config = load_suite_config(root)
        selected = config["tool"]["anechoic"]["test_suite"][
            "functional_test_modules"
        ]
        if not isinstance(selected, list):
            raise ValueError("functional_test_modules must be a list")
        modules = _select_test_modules(
            root,
            discovered,
            tuple(path for path in selected if not _studio_module(path)),
        )
        phases = {_test_phase(root, module) for module in modules}
        if not phases <= {"unit", "functional"}:
            raise ValueError(
                "functional_test_modules must select host functional tests"
            )
        return modules
    except (OSError, KeyError, TypeError, tomllib.TOMLDecodeError) as error:
        raise ValueError(
            f"functional_test_modules configuration is invalid: {error}"
        ) from error


def select_phase_modules(
    root, discovered, phase, focused, required, *, image_suite="full"
):
    if phase not in (*HOST_MODULE_PHASES, "full") or image_suite == "fast":
        raise ValueError("Current Studio image and canary tests are disabled")
    discovered = host_module_candidates(root, discovered)
    if required or phase == "functional":
        return _required_unit_modules(root, discovered)
    if phase != "full":
        allowed = {"unit", "functional"} if phase == "unit" else {phase}
        discovered = [
            module
            for module in discovered
            if _test_phase(root, module) in allowed
        ]
    return (
        _select_test_modules(root, discovered, focused)
        if focused is not None
        else discovered
    )
