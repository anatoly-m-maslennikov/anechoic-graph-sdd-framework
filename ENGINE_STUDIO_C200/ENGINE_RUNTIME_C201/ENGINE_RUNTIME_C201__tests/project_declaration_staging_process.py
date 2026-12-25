"""C201/C211/C202 integration: one issued root Declaration, two retained generations."""

import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Change,
    _admitted,
)
from ..live_project_owner import LiveProjectOwner
from ._live_fixture import selected
from .runtime_staging_process import reader


def next_load(owner):
    deadline = monotonic() + 8
    while monotonic() < deadline:
        if (reply := owner.poll("edited", "g2", timeout=0.2)) is not None:
            assert reply.result is not None, reply.error
            return reply.result
    raise AssertionError(
        "The selected root Declaration produced no watcher load"
    )


def rejects_root(admission, candidate):
    try:
        LiveProjectOwner(replace(admission, project_declaration=candidate))
    except ValueError:
        return
    raise AssertionError(f"Invalid Project root accepted: {candidate.name}")


def check(binary, carrier):
    with TemporaryDirectory(prefix="c201-exact-root-", dir="/tmp") as sandbox:
        admission, grants, _, source = selected(
            binary, Path(sandbox).resolve()
        )
        exact = admission.project_root / carrier.name
        rejects_root(admission, exact)
        exact.mkdir()
        rejects_root(admission, exact)
        exact.rmdir()
        exact.symlink_to(source)
        rejects_root(admission, exact)
        exact.unlink()
        original = carrier.read_text(encoding="utf-8")
        exact.write_text(original, encoding="utf-8")
        unrelated = exact.with_name(
            "AN-S-9999-SWE-PROJECT_DECLARATION--unselected.md"
        )
        unrelated.write_text(original, encoding="utf-8")
        owner = LiveProjectOwner(replace(admission, project_declaration=exact))
        try:
            first = owner.start("fresh", "startup", "g1").result
            assert first is not None and not first.format_issues
            assert owner.staging is not None
            assert {change.path for change in first.request.changes} == {
                str(exact),
                str(source),
            }
            for path in (unrelated, exact / "descendant.md"):
                forged = replace(
                    first.request, changes=(Change("created", str(path)),)
                )
                assert not _admitted(
                    admission.scope, owner.staging.admission, forged
                )
            exact.write_text(
                original.replace(
                    "## Purpose\n", "## Purpose\n\nNative edit evidence.\n", 1
                ),
                encoding="utf-8",
            )
            second = next_load(owner)
            assert {change.path for change in second.request.changes} == {
                str(exact)
            }
            assert (
                second.request.previous_generation == "g1"
                and second.request.generation == "g2"
            )
            assert (
                second.database_commit.commit_id
                != first.database_commit.commit_id
            )
            rows = reader(owner._adapter, grants)(
                "SELECT filename, valid_from, valid_until FROM anechoic_loader.stg_atoms ORDER BY filename, valid_from"
            )
            expected = sorted(
                [
                    [exact.name, 1, 2],
                    [exact.name, 2, None],
                    [source.name, 1, None],
                ],
                key=lambda row: (row[0], row[1]),
            )
            assert rows == expected, rows
        finally:
            owner.stop()
    print(
        "PASS exact Project Declaration staged at g1 and refreshed at g2; missing file, directory, symlink, sibling and descendant refused"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("carrier", type=Path)
    args = parser.parse_args()
    check(args.binary.resolve(strict=True), args.carrier.resolve(strict=True))
