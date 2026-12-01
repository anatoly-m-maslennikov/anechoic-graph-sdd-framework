"""Bridge selected sources to a private Rust DuckDB staging file."""

from collections import defaultdict
from contextlib import suppress
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from time import time_ns

import duckdb

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    ImportSite,
    NATIVE_DEPENDENCY_LANGUAGES,
    Source,
)


def capture_sources(binary, root, discovered, prior, signature, hashes=None):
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

    scratch = Path("/tmp").resolve(strict=True)
    if scratch.is_relative_to(Path(root).resolve(strict=True)):
        raise ValueError("Realization scratch must stay outside the Project")
    with (
        TemporaryDirectory(
            prefix="anechoic-c61-source-", dir=scratch
        ) as directory,
        TemporaryFile(mode="w+b", dir=directory) as paths,
    ):
        output = Path(directory) / "capture.duckdb"
        for path, (_, _, language) in pending.items():
            paths.write(json.dumps([path, language]).encode("ascii") + b"\n")
        paths.seek(0)
        process = subprocess.run(
            [binary, root, output],
            stdin=paths,
            env={
                **os.environ,
                "TMPDIR": directory,
                "TEMP": directory,
                "TMP": directory,
            },
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            check=False,
            text=True,
        )
        if process.returncode:
            raise RuntimeError(
                "C61 Rust source capture failed with status "
                f"{process.returncode}: {process.stderr.strip()}"
            )
        with duckdb.connect(
            str(output), read_only=True, config={"threads": 1}
        ) as connection:
            staged = _read_stage(connection, pending, signature, hashes)
        reused.update(staged)
        _log_capture(len(staged))
    return reused


def _log_capture(staged_count):
    if not staged_count or os.getenv("ANECHOIC_STARTUP_TIMING") != "1":
        return
    record = {
        "phase": "realization_loader_staged",
        "loader": "rust",
        "source_count": staged_count,
        "timestamp_ns": time_ns(),
    }
    with suppress(OSError, ValueError):
        print(
            f"ANECHOIC_STARTUP_TIMING {json.dumps(record)}",
            file=sys.stderr,
            flush=True,
        )


def _utf8_path(path):
    try:
        return len(path.encode("utf-8")) <= 8_192
    except UnicodeEncodeError:
        return False


def _read_stage(connection, pending, signature, hashes=None):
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
    columns = {
        row[1]
        for row in connection.execute(
            "PRAGMA table_info('sources')"
        ).fetchall()
    }
    digest_column = "sha256" if "sha256" in columns else "NULL"
    for relative, status, digest in connection.execute(
        f"SELECT path, status, {digest_column} FROM sources"
    ).fetchall():
        path, before, language = pending[relative]
        if signature(path) == before:
            if (
                hashes is not None
                and isinstance(digest, str)
                and len(digest) == 64
                and all(char in "0123456789abcdef" for char in digest)
            ):
                hashes[relative] = digest
            observed[relative] = Source(
                language,
                status,
                before,
                tuple(sites.get(relative, ())),
                forwarded=tuple(forwarded.get(relative, ())),
            )
    return observed
