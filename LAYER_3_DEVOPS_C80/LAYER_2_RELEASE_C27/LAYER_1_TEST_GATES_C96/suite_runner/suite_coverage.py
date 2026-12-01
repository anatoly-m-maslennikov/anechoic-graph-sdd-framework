"""Check that runnable tests and Test Package entries belong to suites."""

from collections import Counter
from pathlib import Path
import sys
import tomllib

from ._suite_runner_inputs import _discover_test_files, discover_test_modules
from ._suite_runner_parser import SUITE_PHASES
from .console_suite import registered_web_tests

_SWITCHES = Path(
    "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/test_gates.toml"
)
_PACKAGES = (
    Path(__file__)
    .resolve()
    .with_name("suite_packages.toml")
    .relative_to(Path(__file__).resolve().parents[4])
)


def _read(path):
    with path.open("rb") as stream:
        return tomllib.load(stream)


def _switch_findings(root):
    plan = _read(root / _SWITCHES)
    for key in sorted(
        plan.keys()
        - {
            "functional_mode",
            "suites",
            "static_checks",
            "storage_import_owners",
        }
    ):
        yield f"{_SWITCHES}: unknown setting {key}"
    if plan.get("functional_mode") not in ("full", "fast"):
        yield f"{_SWITCHES}: functional_mode must be full or fast"
    settings = plan.get("suites", {})
    if not isinstance(settings, dict):
        raise ValueError(f"{_SWITCHES}: invalid [suites] table")
    expected = set(SUITE_PHASES)
    for name in sorted(expected | settings.keys()):
        if name not in expected:
            yield f"{_SWITCHES}: unknown suite {name}"
        elif type(settings.get(name)) is not bool:
            yield f"{_SWITCHES}: expected one boolean switch for {name}"


def _shared_test_entry(path):
    return path.parent.name.endswith("__tests") and path.name.endswith(
        "__shared.py"
    )


def _package_findings(root):
    declarations = _read(root / _PACKAGES)
    registered = Counter()
    for suite, entries in declarations.items():
        if suite not in SUITE_PHASES or not isinstance(entries, list):
            raise ValueError(
                f"{_PACKAGES}: invalid suite registration {suite}"
            )
        if any(not isinstance(entry, str) for entry in entries):
            raise ValueError(f"{_PACKAGES}: invalid entry in {suite}")
        registered.update(entries)
    found = {
        path.relative_to(root).as_posix()
        for path in _discover_test_files(root, _shared_test_entry)
    }
    for path in sorted(found | registered.keys()):
        if path not in found:
            yield f"{path}: registered Test Package entry is missing"
        elif registered[path] != 1:
            yield f"{path}: expected one suite owner, found {registered[path]}"


def _python_findings(root, select_phase_modules):
    modules = discover_test_modules(root)
    selected = set()
    for phase in ("static", "functional", "unit", "image", "canary"):
        selected.update(
            select_phase_modules(root, modules, phase, None, False)
        )
    selected.update(
        select_phase_modules(
            root, modules, "image", None, False, image_suite="fast"
        )
    )
    for path in sorted(set(modules) - selected):
        yield f"{path.relative_to(root)}: test is outside every suite"


def _web_test(path):
    return path.name.endswith(
        tuple(
            f".{kind}.{ext}"
            for kind in ("test", "spec", "e2e")
            for ext in ("ts", "mts", "tsx", "js", "mjs")
        )
    )


def _web_findings(root):
    found = set(_discover_test_files(root, _web_test))
    if found:
        for path in sorted(found - registered_web_tests(root)):
            yield f"{path.relative_to(root)}: test is outside every suite"


def check(root, select_phase_modules):
    findings = []
    try:
        findings.extend(_switch_findings(root))
        if not findings:
            findings.extend(_package_findings(root))
            findings.extend(_python_findings(root, select_phase_modules))
            findings.extend(_web_findings(root))
    except (KeyError, OSError, ValueError) as error:
        findings.append(str(error))
    for finding in findings:
        print(f"Test suite coverage: {finding}", file=sys.stderr)
    return int(bool(findings))
