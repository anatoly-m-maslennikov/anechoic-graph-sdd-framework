"""Run source gates used by the Test Suite and Local Release."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib

from .language_checks import (
    python_boundaries,
    python_bytecode,
    python_launch_policy,
    language_checks__shared as source_languages,
)
from .source_inventory import source_line_length, source_sizes
from .source_inventory.source_timeouts import check as check_source_timeouts
from .suite_config import load_suite_config


CODE_ROOTS = (
    "LAYER_4_ENGINE_STUDIO_C14",
    "LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27",
    "LAYER_5_USER_SETUP_C65",
)
FRAMEWORK = Path(__file__).resolve().parents[3]
ENGINE_CONFIG = (
    "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/pyproject.toml"
)
ESLINT_CONFIGS = (
    "eslint.config.js",
    "eslint.config.mjs",
    "eslint.config.cjs",
    "eslint.config.ts",
    "eslint.config.mts",
    "eslint.config.cts",
    ".eslintrc",
    ".eslintrc.js",
    ".eslintrc.cjs",
    ".eslintrc.json",
    ".eslintrc.yaml",
    ".eslintrc.yml",
)


def npm_static_commands(root):
    "Find package-owned type checks and configured TypeScript lint commands."
    for name in CODE_ROOTS:
        for folder, dirs, files in os.walk(root / name, followlinks=False):
            dirs[:] = sorted(
                d
                for d in dirs
                if not d.startswith(".")
                and d.casefold() not in python_boundaries._EXCLUDED
                and not (Path(folder) / d).is_symlink()
            )
            if "package.json" not in files:
                continue
            package = Path(folder)
            data = json.loads(
                (package / "package.json").read_text(encoding="utf-8")
            )
            scripts = data.get("scripts", {})
            if scripts.get("check:types"):
                yield package, "check:types"
            dependencies = {
                **data.get("dependencies", {}),
                **data.get("devDependencies", {}),
            }
            typed = (
                "typescript-eslint" in dependencies
                or "@typescript-eslint/eslint-plugin" in dependencies
            )
            configured = "eslintConfig" in data or any(
                (package / config).is_file() for config in ESLINT_CONFIGS
            )
            if (
                typed
                and "eslint" in dependencies
                and configured
                and scripts.get("lint")
            ):
                yield package, "lint"


def _run(label, command, root, timeout):
    print(f"Static check: {label}", flush=True)
    try:
        return subprocess.run(
            command, cwd=root, check=False, timeout=timeout
        ).returncode
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Static check failed: {label}: {error}", file=sys.stderr)
        return 1


def _python_quality(root, *, advisory):
    ruff = (sys.executable, "-B", "-m", "ruff")
    yield _run(
        "Ruff lint",
        (
            *ruff,
            "check",
            "--config",
            ENGINE_CONFIG,
            "--extend-select",
            "F401,B006",
            "--no-fix",
            *CODE_ROOTS,
        ),
        root,
        60,
    )
    path = root / ENGINE_CONFIG
    try:
        config = (
            tomllib.loads(path.read_text(encoding="utf-8")).get("tool", {})
            if path.is_file()
            else {}
        )
    except (OSError, ValueError) as error:
        print(
            f"Static check failed: {ENGINE_CONFIG}: {error}", file=sys.stderr
        )
        yield 1
        return
    yield from _configured_python_quality(root, config, ruff, advisory)


def _configured_python_quality(root, config, ruff, advisory):
    if "ruff" in config:
        format_result = _run(
            "Ruff format",
            (
                *ruff,
                "format",
                "--check",
                "--config",
                ENGINE_CONFIG,
                *CODE_ROOTS,
            ),
            root,
            60,
        )
        if not advisory:
            yield format_result
    if "mypy" in config:
        yield _run(
            "Mypy",
            (
                sys.executable,
                "-B",
                "-m",
                "mypy",
                "--config-file",
                ENGINE_CONFIG,
            ),
            root,
            120,
        )


def _typed_web(root):
    try:
        for package, command in npm_static_commands(root):
            yield _run(
                f"npm run {command} in {package.relative_to(root)}",
                ("npm", "run", command),
                package,
                120,
            )
    except (OSError, ValueError) as error:
        print(
            f"Static check failed: npm configuration: {error}", file=sys.stderr
        )
        yield 1


def _boundary_checks(root):
    try:
        config = load_suite_config(root)
    except FileNotFoundError:
        config = {}
    settings = config.get("tool", {}).get("anechoic", {}).get("test_suite", {})
    imports = settings.get("enforce_import_analysis", True)
    if type(imports) is not bool:
        raise ValueError("enforce_import_analysis must be a boolean")
    suite = root / CODE_ROOTS[0] / "FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS"
    scope = ()
    if (suite / "test_suite__pub.py").is_file():
        scope = ("--require-state",)
        if imports:
            scope = ("--import-component", "C14", *scope)
    if imports:
        yield _run(
            "import ownership",
            (
                sys.executable,
                "-B",
                "-m",
                "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
                "FEATURE_IMPORT_GRAPH_C61.import_ownership",
                str(root.resolve()),
            ),
            FRAMEWORK / CODE_ROOTS[0],
            90,
        )
    else:
        print("Static check: import analysis disabled", flush=True)
    yield _run(
        "Manifest boundaries",
        (
            sys.executable,
            "-B",
            "-m",
            "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.state_lint",
            str(root.resolve()),
            *scope,
        ),
        FRAMEWORK,
        120,
    )


def _line_length_prerequisite(root):
    try:
        if (
            source_line_length.enabled(root)
            and not source_line_length.checker_tool(root)
        ):
            print(
                "EditorConfig Checker is missing. Prepare the locked Host Test "
                "environment with release.py local --prepare-environment "
                "--project-root <source-checkout> --run-id <id>.",
                file=sys.stderr,
            )
            return False
    except (OSError, ValueError) as error:
        print(f"Line length check failed: {error}", file=sys.stderr)
        return False

    return True


def check(root):
    from .functional_suite import select_phase_modules
    from .suite_runner.suite_runner__shared import check_suite_coverage
    from .test_suite__pub import CHECK_MODULE_SIZE, CHECK_TEST_PACKAGE_IMPORTS

    if not _line_length_prerequisite(root):
        return 2

    advisory_root = os.environ.get("ANECHOIC_ADVISORY_SOURCE_CHECKS")
    advisory = advisory_root == str(root.resolve())
    if advisory:
        print(
            "Static advisory checks: Python bytecode, Ruff format, "
            "source size and 67 Rule, source languages",
            flush=True,
        )
    checks = [
        check_suite_coverage(root, select_phase_modules),
        *_python_quality(root, advisory=advisory),
        source_line_length.check(root),
        check_source_timeouts(root),
        python_boundaries.check(root),
        python_launch_policy.check(root),
        (
            source_languages.test_package_access__shared.check(
                root, python_boundaries
            )
            if CHECK_TEST_PACKAGE_IMPORTS
            else 0
        ),
        *_typed_web(root),
        *_boundary_checks(root),
    ]
    source_checks = (
        python_bytecode.check(root),
        source_sizes.check(root, module_size=CHECK_MODULE_SIZE),
        source_languages.check(root),
    )
    return int(any(checks) or (not advisory and any(source_checks)))
