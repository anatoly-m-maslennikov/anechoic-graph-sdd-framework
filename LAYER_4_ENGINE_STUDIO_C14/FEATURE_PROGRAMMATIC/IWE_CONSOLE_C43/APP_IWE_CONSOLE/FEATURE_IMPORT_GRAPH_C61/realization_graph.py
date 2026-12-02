"Add the beta Code Unit projection to an existing Realization Graph capture."

import argparse
from collections import defaultdict
from contextlib import closing
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys

from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

from .analysis.analysis__shared import (
    measure_code,
    open_analysis,
    python_context_restoration,
    python_import_order,
)
from FEATURE_PROGRAMMATIC.realization_contracts.source_graph.source_graph__shared import (
    python_code_units,
)
from .realization_graph_cli import main as run_graph_build
from .call_graph import project_call_sites
from .RESOLUTION.graph_inputs import graph_input_signature
from .web_analysis.web_analysis__shared import (
    web_export_aliases,
    web_import_review,
)


def _imports(sources, occurrences):
    matches = defaultdict(lambda: defaultdict(set))
    for _, source, target, written, line, _, status, type_only in occurrences:
        path = source.removeprefix("module:")
        if path in sources and not type_only:
            module = (
                target.removeprefix("module:")
                if status == "internal" and target
                else None
            )
            matches[path][line, written].add(
                module if module in sources else None
            )
    return {
        path: {
            key: next(iter(targets))
            for key, targets in sites.items()
            if len(targets) == 1 and None not in targets
        }
        for path, sites in matches.items()
    }


def _web_code_units(sources, imports, *, include_sites=False):
    script = Path(__file__).parent / "web_analysis" / "web_code_units.ts"
    links = {
        path: [
            [line, written, target]
            for (line, written), target in sites.items()
        ]
        for path, sites in imports.items()
        if path in sources
    }
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"NODE_OPTIONS", "NODE_PATH"}
    }
    timeout = runtime_timeout("analysis")
    try:
        result = subprocess.run(
            ["node", str(script)],
            input=json.dumps(
                {
                    "sources": sources,
                    "imports": links,
                    "include_sites": include_sites,
                }
            ),
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
        )
    except subprocess.TimeoutExpired as error:
        raise ValueError("Code Unit scanner exceeded its timeout") from error
    if result.returncode:
        raise ValueError(f"Code Unit scanner failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def _owner(path, ownership):
    if ownership is not None and (owner := ownership.owner(path)) is not None:
        return owner["id"]
    return PurePosixPath(path).parent.as_posix()


def _exported_state(web, occurrences, ownership):
    for path, line, column, target, name in web_export_aliases(
        web, occurrences
    ):
        if target is None:
            yield (
                path,
                line,
                column,
                "web_exported_state",
                "unresolved",
                f"Owner of {name} is unresolved",
            )
        elif (owner := _owner(target, ownership)) != _owner(path, ownership):
            yield (
                path,
                line,
                column,
                "web_exported_state",
                "confirmed",
                f"Write to {target}:{name} owned by {owner}",
            )


def _call_inputs(sources, read_source):
    python, web = {}, {}
    for path, source in sources.items():
        if source.status == "parsed" and source.language == "python":
            python[path] = read_source(path)
        elif source.status == "parsed" and source.language in {
            "javascript",
            "typescript",
        }:
            web[path] = read_source(path)
    return python, web


def _call_rows(python, web, occurrences, *, include_sites=False):
    imports = _imports(python | web, occurrences)
    units, calls = python_code_units(python, imports)
    sites = []
    if web:
        web_units, web_calls, *raw = _web_code_units(
            web, imports, include_sites=include_sites
        )
        units.extend(web_units)
        calls.extend(web_calls)
        if raw:
            (sites,) = raw
    return (units, calls, sites) if include_sites else (units, calls)


def _derive_rows(root, sources, occurrences, read_source, ownership):
    python, web = _call_inputs(sources, read_source)
    units, calls, web_sites = _call_rows(
        python, web, occurrences, include_sites=True
    )
    findings = [
        *python_import_order(python, occurrences),
        *python_context_restoration(python),
    ]
    if web:
        findings.extend(web_import_review(root, web, occurrences))
        findings.extend(_exported_state(web, occurrences, ownership))
    return {
        "code_units": units,
        "code_unit_calls": calls,
        "call_sites": project_call_sites(
            python, units, calls, ownership, web_sites=web_sites
        ),
        "antipattern_findings": findings,
    }


def _input_signature(request):
    if (
        not isinstance(request, dict)
        or set(request) != {"root", "config"}
        or not isinstance(request["root"], str)
        or not isinstance(request["config"], dict)
    ):
        raise ValueError("Expected a Project root and graph configuration")
    signature = graph_input_signature(Path(request["root"]), request["config"])
    if signature is None:
        return None

    source = Path(__file__).resolve()
    architecture = source.parents[3] / "ARCHITECTURE_ANALYSIS_C73"
    analyzers = [
        source,
        architecture / "analysis_worker.py",
        architecture
        / "IMPLEMENTATION_VERIFICATION_C74"
        / "source_analysis/code_units__shared.py",
        source.parents[3]
        / "realization_contracts/source_graph/source_graph__shared.py",
    ]
    for folder, suffix in (
        ("analysis", "*.py"),
        ("web_analysis", "*.py"),
        ("web_analysis", "*.ts"),
    ):
        analyzers.extend(sorted(source.with_name(folder).glob(suffix)))
    try:
        hashes = [sha256(path.read_bytes()).hexdigest() for path in analyzers]
    except OSError:
        return None
    witness = json.dumps([signature, *hashes], separators=(",", ":"))
    return sha256(witness.encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--input-signature", action="store_true")
    mode.add_argument(
        "--watcher-replay", action="store_true", help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--graph-only", action="store_true", help=argparse.SUPPRESS
    )
    args = parser.parse_args()
    if args.input_signature:
        try:
            signature = _input_signature(json.load(sys.stdin))
        except (OSError, ValueError) as error:
            print(f"realization graph inputs: {error}", file=sys.stderr)
            return 1
        print(json.dumps({"signature": signature}))
        return 0
    if args.graph_only:
        return run_graph_build(
            _derive_rows,
            None,
            watcher_replay=args.watcher_replay,
            include_state=False,
        )
    with closing(open_analysis()) as analysis:
        return run_graph_build(
            _derive_rows,
            partial(measure_code, analysis=analysis),
            watcher_replay=args.watcher_replay,
        )


if __name__ == "__main__":
    raise SystemExit(main())
