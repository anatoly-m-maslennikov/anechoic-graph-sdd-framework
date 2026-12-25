"""Resolve grouped Static check severities for a source checkout."""

import sys
import tomllib
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from contextvars import ContextVar
from io import StringIO

_PATH = "LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/test_gates.toml"
_GROUPS = {
    "tests": {"suite_coverage", "static_tests"},
    "format": {"ruff_format", "prose_comments"},
    "types_and_data_models": {"mypy", "web_types", "source_languages"},
    "lint": {"ruff_lint", "web_lint", "prose_writing", "python_dead_ends"},
    "size_and_complexity": {
        "module_statements",
        "function_statements",
        "nesting",
        "parameters",
        "technical_debt",
    },
    "boundaries": {
        "python_roots",
        "import_ownership",
        "test_package_access",
        "code_access",
        "call_boundaries",
        "state_boundaries",
        "storage_imports",
        "python_write_encapsulation",
        "python_module_encapsulation",
        "resource_obligations",
        "failure_paths",
        "hidden_failures",
        "encapsulation_contracts",
    },
    "python_runtime": {"timeouts", "launches", "bytecode", "studio_resource_caps"},
}
_MODES = ("off", "warning", "error")
_OPTIONAL = {
    "studio_resource_caps",
    "prose_writing",
    "python_dead_ends",
    "failure_paths",
    "hidden_failures",
    "technical_debt",
}
_RESULTS = ContextVar("static_check_results", default=None)


def _check_mode(group, name, mode, default):
    if name == "technical_debt":
        if mode not in ("off", "report"):
            raise ValueError(
                f"static_checks.{group}.{name}: expected off or report"
            )
        return mode
    if mode == "default":
        return default
    if mode not in _MODES:
        raise ValueError(
            f"static_checks.{group}.{name}: expected default or {_MODES}"
        )
    return mode


def load(root):
    try:
        with (root / _PATH).open("rb") as stream:
            document = tomllib.load(stream)
    except FileNotFoundError:
        return None
    if "static_checks" not in document:
        return None
    groups = document["static_checks"]
    if not isinstance(groups, dict) or groups.keys() != _GROUPS.keys():
        raise ValueError("expected one [static_checks] table for each group")
    modes = {}
    for group, names in _GROUPS.items():
        checks = groups[group]
        if not isinstance(checks, dict) or (
            not (names - _OPTIONAL) | {"status"} <= checks.keys()
            or not checks.keys() <= names | {"status"}
        ):
            raise ValueError(
                f"static_checks.{group} must define status and {sorted(names)}"
            )
        default = checks["status"]
        if default not in _MODES:
            raise ValueError(
                f"static_checks.{group}.status: expected {_MODES}"
            )
        for name in names:
            modes[name] = _check_mode(
                group, name, checks.get(name, "off"), default
            )
    return modes


@contextmanager
def collect(results):
    token = _RESULTS.set(results)
    try:
        yield
    finally:
        _RESULTS.reset(token)


def collecting():
    return _RESULTS.get() is not None


def record(
    name, mode, status, *, stdout="", stderr="", findings=None, metrics=None
):
    results = _RESULTS.get()
    if results is None:
        return
    group = next(group for group, names in _GROUPS.items() if name in names)
    result = (
        "green"
        if status == 0
        else ("yellow" if status == 1 and mode == "warning" else "red")
    )
    results.append(
        {
            "path": name,
            "group": group,
            "severity": mode,
            "result": result,
            "exit_code": status,
            "findings": findings,
            "stdout": stdout,
            "stderr": stderr,
            **({"metrics": metrics} if metrics is not None else {}),
        }
    )


def _execute(name, mode, check, args, kwargs):
    if not collecting():
        return check(*args, **kwargs)
    with (
        redirect_stdout(StringIO()) as output,
        redirect_stderr(StringIO()) as errors,
    ):
        result = check(*args, **kwargs)
    stdout, stderr = output.getvalue(), errors.getvalue()
    print(stdout, end="", flush=True)
    print(stderr, end="", file=sys.stderr, flush=True)
    record(name, mode, result, stdout=stdout, stderr=stderr)
    return result


def run(name, mode, check, *args, **kwargs):
    if mode == "off":
        return 0
    result = _execute(name, mode, check, args, kwargs)
    if result == 1 and mode == "warning":
        print(f"Static warning: {name} reported findings", file=sys.stderr)
        return 0
    return result
