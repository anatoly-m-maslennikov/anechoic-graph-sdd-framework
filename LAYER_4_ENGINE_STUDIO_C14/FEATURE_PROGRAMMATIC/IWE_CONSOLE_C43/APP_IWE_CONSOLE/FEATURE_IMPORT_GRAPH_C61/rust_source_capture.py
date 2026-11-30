"""Bridge selected sources to a private Rust DuckDB staging file."""

import json
import subprocess
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

import duckdb

from .SOURCE_CAPTURE.source_language import NATIVE_DEPENDENCY_LANGUAGES
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    ImportSite,
    Source,
)


def capture_sources(binary, root, discovered, prior, signature):
    reused = {}
    pending = {}
    for relative, path, language in discovered:
        if (
            language != "python"
            and language not in NATIVE_DEPENDENCY_LANGUAGES
        ) or not _utf8_path(relative):
            continue
        current = signature(path)
        previous = prior.get(relative)
        if (
            previous is not None
            and previous.status in {"parsed", "parse_error"}
            and previous.language == language
            and previous.signature == current
        ):
            reused[relative] = previous
        else:
            pending[relative] = (path, current, language)
    if not pending:
        return reused

    with (
        TemporaryDirectory(prefix="anechoic-c61-source-") as directory,
        TemporaryFile(mode="w+b") as paths,
    ):
        output = Path(directory) / "capture.duckdb"
        for path, (_, _, language) in pending.items():
            paths.write(json.dumps([path, language]).encode("ascii") + b"\n")
        paths.seek(0)
        process = subprocess.run(
            [binary, root, output],
            stdin=paths,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if process.returncode:
            raise RuntimeError(
                "C61 Rust source capture failed with status "
                f"{process.returncode}"
            )
        with duckdb.connect(
            str(output), read_only=True, config={"threads": 1}
        ) as connection:
            reused.update(_read_stage(connection, pending, signature))
    return reused


def _utf8_path(path):
    try:
        return len(path.encode("utf-8")) <= 8_192
    except UnicodeEncodeError:
        return False


def _read_stage(connection, pending, signature):
    sites = defaultdict(list)
    forwarded = defaultdict(list)
    for path, module, name, level, line, col, image in connection.execute(
        "SELECT path, module, name, level, line, col, image "
        "FROM sites ORDER BY path, ordinal"
    ).fetchall():
        sites[path].append(
            ImportSite(module, name, level, line, col, previous_image=image)
        )
    for path, bound, name, line, col in connection.execute(
        "SELECT path, bound, name, line, col FROM forwarded "
        "ORDER BY path, ordinal"
    ).fetchall():
        forwarded[path].append((bound, name, line, col))

    observed = {}
    for relative, status in connection.execute(
        "SELECT path, status FROM sources"
    ).fetchall():
        path, before, language = pending[relative]
        if signature(path) == before:
            observed[relative] = Source(
                language,
                status,
                before,
                tuple(sites.get(relative, ())),
                forwarded=tuple(forwarded.get(relative, ())),
            )
    return observed
