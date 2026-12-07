"""Project Python bindings and Code Units for Static checks."""

from contextlib import closing

from .analysis.analysis__shared import open_analysis
from .import_ownership import _forwarding, _owner, _provider, _statement_sites
from .realization_graph import _call_inputs, _call_rows
from .RESOLUTION.code_access_occurrences import code_access_occurrences
from .RESOLUTION.RESOLUTION__shared import resolve
from .SOURCE_CAPTURE.SOURCE_CAPTURE__shared import capture
from .STATE_ANALYSIS.STATE_ANALYSIS__shared import _read


def _python_sources(root, paths):
    sources = capture(
        root,
        None,
        tuple(paths),
        changes=[{"new_path": path} for path in paths],
    )
    return {
        path: source
        for path, source in sources.items()
        if source.language == "python"
    }


def python_unit_sites(root, paths):
    sources = _python_sources(root, paths)
    _, occurrences, _ = resolve(root, sources, None)
    python, _ = _call_inputs(
        sources, lambda path: _read(root, path, sources[path])
    )
    with closing(open_analysis()) as analysis:
        return _call_rows(python, {}, occurrences, analysis)


def python_module_bindings(root, paths):
    sources = _python_sources(root, paths)
    _, sites = code_access_occurrences(root, sources, None)
    links = _forwarding(sources, _statement_sites(sites))
    return {
        "imports": [
            (
                site.source_path,
                site.line,
                site.column,
                site.written,
                path,
                site.unit,
            )
            for site in sites
            if (path := _provider(site, sources)) is not None
            and site.unit != "*"
        ],
        "exports": [
            (*binding, *owner)
            for binding in sorted(links)
            if (owner := _owner(binding, links)) is not None
        ],
    }
