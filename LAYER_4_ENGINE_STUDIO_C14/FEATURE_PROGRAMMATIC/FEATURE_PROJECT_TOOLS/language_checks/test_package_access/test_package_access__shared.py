"""Check Test Package imports."""

import ast
from collections import defaultdict
import json
from pathlib import Path
from posixpath import normpath
import subprocess
import sys
import tokenize
import tomllib

_TOOLS = Path(
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS"
)
_REGISTRY = _TOOLS / "suite_runner/suite_packages.toml"
_SUITE = _TOOLS / "test_suite__shared.py"
_FRONTEND = (
    Path("LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE")
    / "FEATURE_IWE_CONSOLE_FRONTEND"
)
_WEB = tuple(".ts .tsx .mts .cts .js .jsx .mjs .cjs .svelte".split())


def _test_package(path):
    return next(
        (
            part
            for part in (path, *path.parents)
            if part.name.endswith("__tests")
        ),
        None,
    )


def _violation(source, target, suite_entries):
    package = _test_package(target)
    if package is not None:
        return _test_package(source) != package and not (
            source == _SUITE and target in suite_entries
        )
    return (
        "test_support" in target.parts
        and _test_package(source) is None
        and "test_support" not in source.parts
    )


def _python_modules(paths):
    modules, suffixes = {}, defaultdict(set)
    for path in paths:
        if path.suffix != ".py":
            continue
        key = path.with_suffix("")
        if key.name == "__init__":
            key = key.parent
        modules[key] = path
        for parent in key.parents:
            modules.setdefault(parent, parent)
    for key in modules:
        for start, part in enumerate(key.parts):
            if part.endswith("__tests"):
                suffixes[key.parts[start:]].add(key)
    return modules, suffixes


def _python_target(file, written, level, modules, suffixes, child_roots):
    parts = tuple(written.split(".")) if written else ()
    if level > len(file.parts):
        return None
    roots = (file.parent, file.parent.parent, Path(), *map(Path, child_roots))
    if level:
        roots = (file.parents[level - 1],)
    for length in range(len(parts), -1 if level else 0, -1):
        for root in roots:
            if (key := root.joinpath(*parts[:length])) in modules:
                return modules[key]
        if not level:
            matches = suffixes.get(parts[:length], ())
            if len(matches) == 1:
                return modules[next(iter(matches))]
    return None


def _python_violations(root, paths, suite_entries, boundaries):
    modules, suffixes = _python_modules(paths)
    for path in paths:
        if path.suffix != ".py":
            continue
        with tokenize.open(root / path) as stream:
            tree = ast.parse(stream.read(), filename=str(path))
        for line, name, level in boundaries._imports(tree):
            target = _python_target(
                path,
                name,
                level,
                modules,
                suffixes,
                boundaries.PYTHON_CHILD_ROOTS,
            )
            if target is not None and _violation(path, target, suite_entries):
                yield path, line, target


def _web_target(path, site, paths):
    name = site["module"]
    if name.startswith("."):
        base = path.parent
        anchor = site.get("anchor")
        if anchor == "<unknown-anchor>":
            return None
        if anchor:
            base = (base / anchor).parent
    elif name.startswith("/") and path.is_relative_to(_FRONTEND):
        base, name = _FRONTEND, name.lstrip("/")
    else:
        return None
    target = Path(normpath(base / name))
    if target in paths:
        return target
    for ext in _WEB:
        for candidate in (
            target.parent / (target.name + ext),
            target / ("index" + ext),
        ):
            if candidate in paths:
                return candidate
    return None


def _web_violations(root, paths):
    items = []
    languages = {
        ".svelte": "svelte",
        ".js": "javascript",
        ".mjs": "javascript",
        ".cjs": "javascript",
    }
    for path in paths:
        if path.suffix in _WEB:
            items.append(
                {
                    "path": path.as_posix(),
                    "language": languages.get(path.suffix, "typescript"),
                    "text": (root / path).read_text(encoding="utf-8"),
                }
            )
    if not items:
        return
    scanner = root / _FRONTEND / "scripts/import-graph-scanner.ts"
    result = subprocess.run(
        ("node", str(scanner)),
        input=json.dumps(items),
        capture_output=True,
        check=True,
        text=True,
        cwd=root,
    )
    for file, row in json.loads(result.stdout).items():
        path = Path(file)
        if row["status"] != "parsed":
            raise ValueError(f"{path}: {row['error']}")
        for site in row["sites"]:
            target = _web_target(path, site, paths)
            if target is not None and _violation(path, target, ()):
                yield path, site["line"], target


def check(root, boundaries):
    try:
        with (root / _REGISTRY).open("rb") as stream:
            declarations = tomllib.load(stream)
        suite_entries = {
            Path(entry)
            for paths in declarations.values()
            for entry in paths
            if Path(entry).name.endswith("__shared.py")
        }
        paths = {
            path.relative_to(root)
            for child in boundaries.PYTHON_CHILD_ROOTS
            for path in boundaries._sources(root / child, (".py", *_WEB))
        }
        findings = sorted(
            {
                *_python_violations(root, paths, suite_entries, boundaries),
                *_web_violations(root, paths),
            }
        )
    except (
        OSError,
        SyntaxError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        print(f"Test Package import check failed: {error}", file=sys.stderr)
        return 1
    print(
        f"Static check: Test Package imports: {len(findings)} violations",
        flush=True,
    )
    for path, line, target in findings:
        print(
            f"{path}:{line}: Test Package import denied: {target}",
            file=sys.stderr,
        )
    return int(bool(findings))
