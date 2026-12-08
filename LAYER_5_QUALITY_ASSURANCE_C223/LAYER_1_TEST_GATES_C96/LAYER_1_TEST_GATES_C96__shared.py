"""Load the Local Release gate plan for a new run."""

import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictStr

_CONFIG = Path(__file__).with_name("test_gates.toml")
PREFLIGHT = "preflight tests"
FUNCTIONAL = "functional tests"
UNIT = "unit tests"
CONSOLE = "console tests"
HOST_GATES = ("static tests", "dev e2e canary", FUNCTIONAL, UNIT, CONSOLE)
IMAGE_GATES = ("verify candidate image", "verify candidate canary")
GATE_NAMES = (PREFLIGHT, *HOST_GATES, *IMAGE_GATES)
SUITE_NAMES = (
    "preflight",
    "static",
    "dev-canary",
    "functional",
    "unit",
    "console",
    "image-tests",
    "canary",
)
SUITES = ("off", "full", "fast")


class GateSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    suites: dict[str, StrictBool]
    functional_mode: Literal["full", "fast"]
    static_checks: (
        dict[str, dict[str, Literal["default", "off", "warning", "error"]]]
        | None
    ) = None
    storage_import_owners: (
        dict[Literal["filesystem", "database"], list[StrictStr]] | None
    ) = None
    failure_paths: list[dict[str, object]] = Field(default_factory=list)
    encapsulation_contracts: list[dict[str, object]] = Field(default_factory=list)
    resource_obligations: list[dict[str, object]] = Field(default_factory=list)


def load_gate_plan(requested):
    try:
        document = tomllib.loads(_CONFIG.read_text(encoding="utf-8"))
        settings = GateSettings.model_validate(document)
        if settings.suites.keys() != set(SUITE_NAMES):
            raise ValueError(
                f"expected one switch for each suite: {', '.join(SUITE_NAMES)}"
            )
    except (OSError, ValueError) as error:
        raise ValueError(
            f"local-release-test-gates-invalid: {_CONFIG}: {error}"
        ) from error
    suite = requested
    if suite is None:
        suite = (
            settings.functional_mode
            if settings.suites["functional"]
            else "off"
        )
    if suite not in SUITES:
        raise ValueError("local-release-functional-suite-invalid")
    settings.suites["functional"] = suite != "off"
    return {
        "functional_suite": suite,
        "test_gates": [
            phase
            for name, phase in zip(SUITE_NAMES, GATE_NAMES, strict=True)
            if settings.suites[name]
        ],
    }


def gate_plan(data):
    if "test_gates" in data:
        return data["test_gates"]
    return expected_gates(data.get("functional_suite", "full"))


def expected_gates(suite):
    return [
        phase
        for phase in GATE_NAMES
        if phase not in {UNIT, CONSOLE}
        and (phase != FUNCTIONAL or suite != "off")
    ]


def valid_gate_plan(data):
    if "test_gates" not in data:
        return True
    plan, suite = data["test_gates"], data.get("functional_suite")
    return (
        isinstance(plan, list)
        and suite in SUITES
        and plan == [gate for gate in GATE_NAMES if gate in plan]
        and (FUNCTIONAL in plan) == (suite != "off")
    )


SUITE = Path(
    "LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/test_suite__pub.py"
)
LEGACY_SUITE = Path(
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/test_suite__pub.py"
)


def gate_command(root, suite_phase, engine, source_bound):
    if source_bound or suite_phase == "preflight":
        argv = (str(engine / ".venv-dev/bin/python"), "-P", "-B", "-u")
    else:
        environment = (
            Path(__file__).resolve().parents[2]
            / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
        )
        argv = (
            "uv",
            "run",
            "--no-compile-bytecode",
            "--project",
            str(environment),
            "--locked",
            "--python",
            "3.14",
            "--managed-python",
            "--no-env-file",
            "--all-groups",
            "python",
            "-P",
            "-B",
            "-u",
        )
    source = engine.parent / SUITE
    script = (
        *argv,
        str(source if source.is_file() else engine.parent / LEGACY_SUITE),
    )
    if suite_phase is None:
        return (*script, "--help")
    return (*script, "--project-root", str(root), "--phase", suite_phase)
