"""Run source gates used by the Test Suite and Local Release."""

import json
import os
import subprocess
import sys
from functools import partial
from pathlib import Path

import tomllib

from . import boundary_lint, static_check_settings
from .encapsulation_contracts import encapsulation_contracts__shared
from .failure_paths import failure_paths__shared, hidden_failures__shared
from .language_checks import (
    studio_resource_caps,
    python_boundaries,
    python_bytecode,
    python_launch_policy,
)
from .language_checks import language_checks__shared as source_languages
from .module_encapsulation import module_encapsulation__shared
from .resource_obligations import resource_obligations__shared
from .source_inventory import prose_lint, source_dead_ends, source_sizes
from .source_inventory import source_inventory__shared as source_comments
from .source_inventory.source_timeouts import check as check_source_timeouts
from .source_inventory.source_write_encapsulation import (
    check as check_write_encapsulation,
)
from .suite_config import load_suite_config

CODE_ROOTS = (
    "LAYER_4_ENGINE_STUDIO_C14",
    "LAYER_6_RELEASE_C27",
    "LAYER_7_USER_SETUP_C65",
    "LAYER_5_QUALITY_ASSURANCE_C223",
    "ENGINE_STUDIO_C200",
)
# Source directory COPY inputs of the Studio image.
# Build-stage inputs, generated artifacts, and Current-only code are not roots.
STUDIO_CODE_ROOTS = ("ENGINE_STUDIO_C200",)
FRAMEWORK = Path(__file__).resolve().parents[2]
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


def npm_static_commands(root, *, code_roots=CODE_ROOTS):
    "Find package-owned type checks and configured TypeScript lint commands."
    for name in code_roots:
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
            manifest = package / "package.json"
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                raise ValueError(
                    f"Invalid Static package manifest {manifest}: {error}"
                ) from error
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
        if not static_check_settings.collecting():
            return subprocess.run(
                command, cwd=root, check=False, timeout=timeout
            ).returncode
        result = subprocess.run(
            command,
            cwd=root,
            check=False,
            timeout=timeout,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
        stdout = result.stdout
        if label == "Manifest boundaries" and "--report" in command:
            stdout = _boundary_results(stdout, result.stderr)
        print(stdout, end="", flush=True)
        print(result.stderr, end="", file=sys.stderr, flush=True)
        return result.returncode
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Static check failed: {label}: {error}", file=sys.stderr)
        return 2


def _boundary_results(stdout, stderr):
    marker = "ANECHOIC_BOUNDARY_STATUS "
    output = []
    entries = []
    for line in stdout.splitlines(keepends=True):
        if line.startswith(marker):
            try:
                entries.extend(json.loads(line[len(marker) :]))
            except (TypeError, ValueError) as error:
                raise ValueError(
                    "Invalid Static manifest-boundary report"
                ) from error
        else:
            output.append(line)
    stdout = "".join(output)
    for name, mode, status in entries:
        static_check_settings.record(
            name, mode, status, stdout=stdout, stderr=stderr
        )
    return stdout


def _command(modes, name, *args):
    return static_check_settings.run(
        name, modes.get(name, "error"), _run, *args
    )


def _python_quality(root, modes, code_roots=CODE_ROOTS):
    ruff = (sys.executable, "-B", "-m", "ruff")
    yield _command(
        modes,
        "ruff_lint",
        "Ruff lint",
        (
            *ruff,
            "check",
            "--config",
            ENGINE_CONFIG,
            "--extend-select",
            "F401,B006",
            "--no-fix",
            *code_roots,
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
    yield from _configured_python_quality(
        root, config, ruff, modes, code_roots
    )


def _configured_python_quality(root, config, ruff, modes, code_roots):
    if "ruff" in config:
        yield _command(
            modes,
            "ruff_format",
            "Ruff format",
            (
                *ruff,
                "format",
                "--check",
                "--config",
                ENGINE_CONFIG,
                *code_roots,
            ),
            root,
            60,
        )
    if "mypy" in config:
        yield _command(
            modes,
            "mypy",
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


def _typed_web(root, modes, code_roots=CODE_ROOTS):
    if modes.get("web_types") == modes.get("web_lint") == "off":
        return
    try:
        commands = npm_static_commands(root, code_roots=code_roots)
        for package, command in commands:
            name = "web_types" if command == "check:types" else "web_lint"
            yield _command(
                modes,
                name,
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


def _legacy_boundary_scope(root):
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
    return imports, scope


def _boundary_scope(modes, *, studio_only=False):
    code = modes["code_access"]
    if studio_only and code != "error":
        raise ValueError("Studio Static Code Access must use error severity")
    state = modes["state_boundaries"]
    scope = (
        "--state-severity",
        state,
        "--call-severity",
        modes["call_boundaries"],
        "--storage-import-severity",
        modes["storage_imports"],
    )
    if state != "off":
        scope += ("--require-state",)
    if code != "off" or studio_only:
        scope += (
            "--import-component",
            "C200" if studio_only else "C14",
            "--import-severity",
            code,
        )
    if studio_only:
        scope += _studio_boundary_inputs()
    if static_check_settings.collecting():
        scope += ("--report",)
    return scope


def _studio_boundary_inputs():
    args = []
    for name in ("model", "model-sha256", "carriers", "declarations"):
        variable = "STUDIO_BOUNDARY_" + name.upper().replace("-", "_")
        if value := os.environ.get(variable):
            args.extend(("--studio-boundary-" + name, value))
    return tuple(args)


def _studio_import_scope():
    roots = (
        item for path in STUDIO_CODE_ROOTS for item in ("--source-root", path)
    )
    return (
        *roots,
        "--python-root",
        ".",
        "--python-root",
        "ENGINE_STUDIO_C200/PROCESSORS_C204",
    )


def _boundary_checks(root, modes=None, *, studio_only=False):
    if modes is None and studio_only:
        raise ValueError("Studio Static requires configured boundary checks")
    if modes is None:
        imports, scope = _legacy_boundary_scope(root)
    else:
        imports, scope = True, _boundary_scope(modes, studio_only=studio_only)
    modes = modes or {}
    if imports:
        yield _command(
            modes,
            "import_ownership",
            "import ownership",
            (
                sys.executable,
                "-B",
                "-m",
                "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
                "FEATURE_IMPORT_GRAPH_C61.import_ownership",
                str(root.resolve()),
                *(_studio_import_scope() if studio_only else ()),
            ),
            FRAMEWORK / CODE_ROOTS[0],
            90,
        )
    else:
        print("Static check: import analysis disabled", flush=True)
    if not studio_only and all(
        modes.get(check) == "off"
        for check in (
            "code_access",
            "state_boundaries",
            "call_boundaries",
            "storage_imports",
        )
    ):
        return
    yield _run(
        "Manifest boundaries",
        (
            sys.executable,
            "-B",
            "-m",
            "LAYER_1_TEST_GATES_C96.boundary_lint",
            str(root.resolve()),
            *scope,
        ),
        FRAMEWORK / CODE_ROOTS[1],
        120,
    )


def _prose_checks(root, *, roots=None):
    try:
        findings = source_comments.check_sources(root, roots=roots)
    except (
        OSError,
        ValueError,
        SyntaxError,
        subprocess.SubprocessError,
    ) as error:
        print(f"Static prose comment check failed: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding, file=sys.stderr)
    return int(bool(findings))


def _suite_checks(root, modes):
    from .functional_suite import select_phase_modules
    from .suite_runner.suite_runner__shared import check_suite_coverage

    yield static_check_settings.run(
        "suite_coverage",
        modes.get("suite_coverage", "error"),
        check_suite_coverage,
        root,
        select_phase_modules,
    )
    yield static_check_settings.run(
        "test_package_access",
        modes.get("test_package_access", "error"),
        source_languages.test_package_access__shared.check,
        root,
        python_boundaries,
    )


def _module_encapsulation(root):
    resolve = partial(
        boundary_lint._request,
        (boundary_lint._REALIZATION, str(root.resolve())),
    )
    return module_encapsulation__shared.check(root, resolve)


def _contract_check(root, checker):
    resolve = partial(
        boundary_lint._request,
        (boundary_lint._REALIZATION, str(root.resolve())),
    )
    return checker(root, static_check_settings._PATH, resolve)


def _source_checks(root, modes, *, code_roots=None):
    scope = {"roots": code_roots} if code_roots is not None else {}
    checks = {
        "timeouts": partial(check_source_timeouts, **scope),
        "python_roots": python_boundaries.check,
        "launches": python_launch_policy.check,
        "bytecode": python_bytecode.check,
        "source_languages": partial(
            source_languages.check, force="source_languages" in modes, **scope
        ),
    }
    optional = {
        "studio_resource_caps": studio_resource_caps.check,
        "prose_writing": prose_lint.check,
        "prose_comments": partial(_prose_checks, **scope),
        "python_dead_ends": source_dead_ends.check,
        "python_write_encapsulation": check_write_encapsulation,
        "python_module_encapsulation": _module_encapsulation,
        "resource_obligations": partial(
            _contract_check, checker=resource_obligations__shared.check
        ),
        "failure_paths": partial(
            _contract_check, checker=failure_paths__shared.check
        ),
        "hidden_failures": partial(
            _contract_check, checker=hidden_failures__shared.check
        ),
        "encapsulation_contracts": partial(
            _contract_check, checker=encapsulation_contracts__shared.check
        ),
    }
    checks.update(
        {name: scan for name, scan in optional.items() if name in modes}
    )
    for name, scan in checks.items():
        yield static_check_settings.run(
            name, modes.get(name, "error"), scan, root
        )
    yield source_sizes.check(
        root, modes, record=static_check_settings.record, **scope
    )


def check(root, *, studio_only: bool = False):
    """Run Static, optionally narrowing checks that accept an explicit source scope."""
    try:
        selected = static_check_settings.load(root)
    except (OSError, ValueError) as error:
        print(f"Static check settings invalid: {error}", file=sys.stderr)
        return 2
    modes = selected or {}
    advisory = os.environ.get("ANECHOIC_ADVISORY_SOURCE_CHECKS")
    if selected is None and advisory == str(root.resolve()):
        modes = dict.fromkeys(
            ("bytecode", "ruff_format", "source_languages"),
            "warning",
        )
    code_roots = STUDIO_CODE_ROOTS if studio_only else CODE_ROOTS
    if studio_only:
        print(
            "Static scope: Studio plus shared source for Ruff, typed-web, languages, comments, sizes, and timeouts. "
            "Import ownership covers Studio source and resolved dependencies.",
            flush=True,
        )
    statuses = [
        *_suite_checks(root, modes),
        *_python_quality(root, modes, code_roots),
        *_typed_web(root, modes, code_roots),
        *_boundary_checks(root, selected, studio_only=studio_only),
        *_source_checks(
            root, modes, **({"code_roots": code_roots} if studio_only else {})
        ),
    ]
    return int(any(statuses))
