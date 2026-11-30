"""Measure implementation files, Test Packages, and Test Assets."""

from pathlib import PurePosixPath

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
        realization_component_paths,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    ADAPTERS_C30__shared import (
        CEILINGS,
        ReadContext,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    text_line_count,
)

from .SOURCE_CAPTURE.SOURCE_CAPTURE__shared import (
    _event_path,
    _git_ignored,
    _iter_files,
)


def _test_sizes(root, reader, sources, tests, totals):
    test_files = {}
    for test_path, owner in sorted(
        tests.items(), key=lambda item: len(item[0].parts)
    ):
        directory = _event_path(root, test_path.as_posix())
        if directory is None or not directory.is_dir():
            continue
        for path in _iter_files(directory):
            relative = path.relative_to(root).as_posix()
            if relative in sources and not (
                relative in test_files and test_files[relative][1]
            ):
                test_files[relative] = owner, False
        assets = directory / "assets"
        if not assets.is_symlink():
            for path in _iter_files(assets, source_only=False):
                test_files[path.relative_to(root).as_posix()] = owner, True
    ignored = _git_ignored(root, test_files)
    for relative, (owner, asset) in test_files.items():
        if relative in ignored:
            continue
        data = reader.read(root / relative, remember=False)
        index = 4 if asset else 2
        totals[owner][index] += len(data)
        totals[owner][index + 1] += text_line_count(data)


def _implementation_sizes(root, reader, sources, tests, totals, component):
    for relative in sources:
        path = PurePosixPath(relative)
        if any(path.is_relative_to(test) for test in tests):
            continue
        if "tests" in path.parts or (
            path.name.startswith("test_")
            and path.suffix == ".py"
            and path.stem.isidentifier()
        ):
            continue
        owner = component(path)
        source_path = _event_path(root, relative)
        if owner in totals and source_path is not None:
            data = reader.read(source_path, remember=False)
            totals[owner][0] += len(data)
            totals[owner][1] += text_line_count(data)


def measure_realization(
    root, control_root, snapshot, sources, nodes, test_edges
):
    reader = ReadContext(roots=[str(root)], limits=dict(CEILINGS))
    packages = {node[3] for node in nodes if node[1] == "package" and node[3]}
    components = realization_component_paths(
        root, control_root, snapshot, packages
    )
    totals = {cid: [0] * 6 for cid in ("C00", *snapshot.components)}

    def component(path):
        return next(
            (
                components[folder.as_posix()]
                for folder in path.parents
                if folder.as_posix() in components
            ),
            None,
        )

    by_key = {node[0]: node[3] for node in nodes}
    tests = {
        PurePosixPath(by_key[test]): owner
        for test, target in test_edges
        if (
            owner := (
                target
                if target in totals
                else component(PurePosixPath(by_key[target]) / "_")
            )
        )
        in totals
    }
    _test_sizes(root, reader, sources, tests, totals)
    _implementation_sizes(root, reader, sources, tests, totals, component)
    return totals
