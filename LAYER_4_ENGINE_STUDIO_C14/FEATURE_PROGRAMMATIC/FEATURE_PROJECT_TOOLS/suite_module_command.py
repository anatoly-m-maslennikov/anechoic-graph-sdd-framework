"""Construct isolated source test module commands and environments."""

import os
from pathlib import Path
import sys
import json
import subprocess
import time

from .full_suite_docker import IMAGE_DEADLINES, image_deadline_mode
from .static_checks import CODE_ROOTS

RESULT_MARKER = "ANECHOIC_TEST_COUNTS "

CHILD = """
import json, os, sys, unittest
sys.path.extend(os.environ.pop("ANECHOIC_TEST_IMPORT_DIRS").split(os.pathsep))
suite = unittest.defaultTestLoader.loadTestsFromName(sys.argv[1])
count = suite.countTestCases()
result = unittest.TextTestRunner(verbosity=2).run(suite)
required_skips = [
    (test.id(), reason) for test, reason in result.skipped
    if len(sys.argv) > 2 or "_e2e" in sys.argv[1] or "_e2e." in test.id()
]
if required_skips:
    label = "functional" if len(sys.argv) > 2 else "integration"
    print("Required " + label + " tests skipped: " + repr(required_skips),
          file=sys.stderr)
print("ANECHOIC_TEST_COUNTS " + json.dumps(
    {"tests": result.testsRun, "skipped": len(result.skipped)}))
if not count:
    print("No test cases loaded", file=sys.stderr)
sys.exit(0 if count and result.wasSuccessful() and not required_skips else 1)
"""


def _module_environment(child, environment, *, image_module):
    inherited = os.environ if environment is None else environment
    environment = {
        key: value
        for key, value in inherited.items()
        if key not in ("PYTHONHOME", IMAGE_DEADLINES)
    }
    environment.update(
        ANECHOIC_DOCKER_E2E="1",
        ANECHOIC_DOCKER_QUERY_E2E="1",
        PYTHONPATH=str(child),
    )
    if image_module:
        environment[IMAGE_DEADLINES] = image_deadline_mode(inherited)
    return environment


def _module_command(child, module, environment, required):
    name = ".".join(module.relative_to(child).with_suffix("").parts)
    command = (sys.executable, "-B")
    if child.name != CODE_ROOTS[0]:
        environment.pop("VIRTUAL_ENV", None)
        environment["UV_PROJECT_ENVIRONMENT"] = str(
            child
            / (
                ".venv-release"
                if child.as_posix().endswith(CODE_ROOTS[1])
                else ".venv-setup"
            )
        )
        command = _uv_command(child)
    return (
        *command,
        "-P",
        "-c",
        CHILD,
        name,
        *(("required",) if required else ()),
    )


def _uv_command(child):
    return (
        "uv",
        "run",
        "--project",
        str(
            (
                child.parent.parent
                if child.as_posix().endswith(CODE_ROOTS[1])
                else child.parent
            )
            / "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72"
            / (
                "release"
                if child.as_posix().endswith(CODE_ROOTS[1])
                else "setup"
            )
        ),
        "--locked",
        "--no-env-file",
        "--python",
        "3.14",
        "--managed-python",
        "python",
        "-B",
    )


def discover_test_modules(root: Path) -> list[Path]:
    """Select source modules outside caches and copied test fixtures."""

    def failed(error: OSError) -> None:
        raise error

    modules = []
    for name in CODE_ROOTS:
        source = root / name
        if source.is_symlink() or not source.is_dir():
            raise OSError(f"source test root is unavailable: {source}")
        for folder, directories, filenames in os.walk(
            source, followlinks=False, onerror=failed
        ):
            directory = Path(folder)
            parts = directory.relative_to(source).parts
            test_package = directory.name == directory.parent.name + "__tests"
            directories[:] = [
                entry
                for entry in directories
                if not entry.startswith(".")
                and entry != "__pycache__"
                and not (test_package and entry == "assets")
                and not (entry == "tests" and "tests" in parts)
            ]
            for entry in directories:
                if (Path(folder) / entry).is_symlink():
                    raise OSError(
                        "source test directory is a symbolic link: "
                        f"{Path(folder) / entry}"
                    )
            for filename in filenames:
                path = Path(folder) / filename
                if (
                    filename.startswith("test_")
                    and path.suffix == ".py"
                    and path.stem.isidentifier()
                    and not path.stem.endswith(("__pub", "__shared"))
                ):
                    if path.is_symlink():
                        raise OSError(
                            f"test module is a symbolic link: {path}"
                        )
                    modules.append(path)
    return sorted(modules)


def _module_result(result, started):
    counts = [
        line[len(RESULT_MARKER) :]
        for line in result.stdout.splitlines()
        if line.startswith(RESULT_MARKER)
    ]
    observed = json.loads(counts[-1]) if counts else {"tests": 0, "skipped": 0}
    return (
        result.returncode == 0 and bool(counts),
        observed["tests"],
        observed["skipped"],
        result.stdout,
        result.stderr,
        time.monotonic() - started,
        None,
    )


def _module_error(error, started):
    stdout = (
        _output_text(error.stdout)
        if isinstance(error, subprocess.TimeoutExpired)
        else ""
    )
    stderr = (
        _output_text(error.stderr)
        if isinstance(error, subprocess.TimeoutExpired)
        else ""
    )
    return (
        False,
        0,
        0,
        stdout,
        stderr,
        time.monotonic() - started,
        str(error),
    )


def _output_text(output: str | bytes | None) -> str:
    return (
        output.decode("utf-8", errors="replace")
        if isinstance(output, bytes)
        else output or ""
    )
