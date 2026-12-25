"""Check named import ownership using resolved Realization Graph sites."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
import sys

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    check_realization_access,
)

from .RESOLUTION.code_access_occurrences import code_access_occurrences
from .SOURCE_CAPTURE.SOURCE_CAPTURE__shared import capture
from .SOURCE_CAPTURE.web_imports import _WEB


def _provider(site, sources):
    if site.status != "internal" or site.target_path is None:
        return None
    path = site.target_path
    if site.target_kind == "package":
        path = (PurePosixPath(path) / "__init__.py").as_posix()
    return path if path in sources else None


def _statement_sites(sites):
    statements = defaultdict(list)
    for site in sites:
        statements[site.source_path, site.line, site.column].append(site)
    return statements


def _forwarding(sources, statements):
    links = {}
    for path, source in sources.items():
        for exported, imported, line, column in source.forwarded:
            candidates = statements[path, line, column]
            if source.language == "python":
                candidates = [
                    site
                    for site in candidates
                    if site.written.endswith(f" import {imported}")
                ]
            if len(candidates) != 1:
                continue
            site = candidates[0]
            provider = _provider(site, sources)
            if provider is not None:
                symbol = site.unit if source.language == "python" else imported
                links[path, exported] = provider, symbol
    return links


def _owner(binding, links):
    visited = set()
    while binding in links:
        if binding in visited:
            return None
        visited.add(binding)
        binding = links[binding]
    return binding


def _named_web_uses(sources):
    named = defaultdict(set)
    for path, source in sources.items():
        for symbol, line, column in source.named_uses:
            named[path, line, column].add(symbol)
    return named


def _report_ancestor_imports(sites, sources):
    depths = Counter()
    for (path, _, _), statement in _statement_sites(sites).items():
        source = PurePosixPath(path).parent
        targets = {
            target
            for site in statement
            if (target := _provider(site, sources)) is not None
        }
        for target in targets:
            entry = PurePosixPath(target)
            if (
                entry.stem.endswith("__shared")
                and entry.parent in source.parents
            ):
                depth = len(source.relative_to(entry.parent).parts)
                depths[depth] += 1
    print(
        f"Child-to-ancestor __shared imports (report only): {depths.total()}"
    )
    for depth, count in sorted(depths.items()):
        print(f"  Depth {depth}: {count}")


def _test_entry_violations(root, sites):
    for (path, line, column), statement in _statement_sites(sites).items():
        tested = next(
            (
                folder.parent
                for folder in PurePosixPath(path).parents
                if folder.name == (folder.parent.name or root.name) + "__tests"
            ),
            None,
        )
        if tested is None:
            continue
        targets = {
            (site.target_path, site.target_kind == "module")
            for site in statement
            if site.status == "internal" and site.target_path is not None
        }
        for name, is_module in sorted(targets):
            target = PurePosixPath(name)
            if (
                not target.is_relative_to(tested)
                or "test_support" in target.parts
            ):
                continue
            if any(part.endswith("__tests") for part in target.parts):
                continue
            if (
                is_module
                and target.parent == tested
                and target.stem.endswith(("__shared", "__public"))
            ):
                continue
            yield path, line, column, target, tested


def _report_test_entries(root, sites):
    findings = list(_test_entry_violations(root, sites))
    print(
        f"Package test entry imports (report only): {len(findings)} violations",
        flush=True,
    )
    for path, line, column, target, tested in findings:
        print(
            f"{path}:{line}:{column + 1}: Package test entry violation: "
            f"{target}. Use the entry of {tested}."
        )


def check(sources, sites):
    """Yield imports whose named symbols pass through a foreign Package."""
    links = _forwarding(sources, _statement_sites(sites))
    named_web_uses = _named_web_uses(sources)
    for site in sites:
        provider = _provider(site, sources)
        if provider is None:
            continue
        names = (
            (site.unit,)
            if site.unit is not None
            else named_web_uses[site.source_path, site.line, site.column]
        )
        for name in sorted(names):
            owner = _owner((provider, name), links)
            if (
                owner is not None
                and PurePosixPath(owner[0]).parent
                != PurePosixPath(provider).parent
            ):
                yield site, name, owner


def _dependency_scope(sources, sites, roots):
    """Select root sources and the resolved source providers they import."""
    prefixes = tuple(PurePosixPath(root) for root in roots)
    selected = set()
    paths = {PurePosixPath(path): path for path in sources}
    for prefix in prefixes:
        if prefix.is_absolute() or ".." in prefix.parts:
            raise ValueError(f"Invalid import ownership source root: {prefix}")
        matches = {
            path for file, path in paths.items() if file.is_relative_to(prefix)
        }
        if not matches:
            raise ValueError(f"No source files under import root: {prefix}")
        selected.update(matches)
    by_source = defaultdict(set)
    for site in sites:
        provider = _provider(site, sources)
        if provider is not None:
            by_source[site.source_path].add(provider)
    entries = defaultdict(set)
    for path in sources:
        file = PurePosixPath(path)
        if file.stem.endswith(("__shared", "__public")):
            entries[file.parent].add(path)
    pending = list(selected)
    seen_folders = set()
    while pending:
        path = pending.pop()
        required = set(by_source[path])
        for folder in PurePosixPath(path).parents:
            if folder not in seen_folders:
                required.update(entries[folder])
                seen_folders.add(folder)
        for provider in required - selected:
            selected.add(provider)
            pending.append(provider)
    return (
        {path: source for path, source in sources.items() if path in selected},
        tuple(site for site in sites if site.source_path in selected),
    )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--source-root", action="append", default=[])
    parser.add_argument("--python-root", action="append", default=[])
    args = parser.parse_args()
    try:
        root = args.project_root.resolve(strict=True)
        sources = capture(root, None)
        _, sites = code_access_occurrences(
            root, sources, tuple(args.python_root) or None
        )
        if args.source_root:
            sources, sites = _dependency_scope(sources, sites, args.source_root)
        entry_problems = check_realization_access(None, sources)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"import ownership: {error}", file=sys.stderr)
        return 2
    _report_ancestor_imports(sites, sources)
    _report_test_entries(root, sites)
    unsupported = any(
        source.language in _WEB and source.status == "unsupported"
        for source in sources.values()
    )
    if unsupported:
        print(
            (
                "import ownership: use the framework-local Node, TypeScript "
                "and Svelte parsers to check web imports"
            ),
            file=sys.stderr,
        )
    failed = False
    for *_, reason in entry_problems:
        failed = True
        print(reason, file=sys.stderr)
    for site, name, (owner, original) in check(sources, sites):
        failed = True
        package = PurePosixPath(owner).parent.as_posix()
        symbol = (
            original if original is not None else PurePosixPath(owner).stem
        )
        print(
            f"{site.source_path}:{site.line}:{site.column + 1}: "
            f"{name} passes through {site.target_path}. "
            f"Import {symbol} from the defining Package's entry ({package}).",
            file=sys.stderr,
        )
    return 2 if unsupported else int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
