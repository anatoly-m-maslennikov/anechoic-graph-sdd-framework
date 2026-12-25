"""Disposable process control for AN-S-4737@3; never connects to MCP or Docker."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .live_canary_cleanup import (
    CanaryFiles,
    CanaryUnsettled,
    ConfirmedQueryFileCleanup,
    Evidence,
)

_IDS = ("AN-S-1", "AN-S-2")
_EFFECTS = (
    ("create", _IDS[0], 1, "draft"),
    ("status", _IDS[0], 1, "ready"),
    ("revise", _IDS[0], 2, "draft"),
    ("copy", _IDS[1], 1, "draft"),
)


def _require(condition, message):
    if not condition:
        raise AssertionError(message)


def _prepare_control(workspace, outcome):
    root = workspace / outcome
    owner = root / "control" / "existing-component"
    for name in ("01_draft", "02_ready", "09_archived"):
        (owner / name).mkdir(parents=True)
    neighbors = (
        owner / "component-declaration.md",
        owner / "01_draft" / "AN-S-99@1-draft-OTHER.md",
        owner / "09_archived" / "AN-S-1@9-OTHER.md",
    )
    for path in neighbors:
        path.write_bytes(b"pre-existing source\n")
    return root, owner, neighbors


def _perform_effects(files, outcome):
    paths = []
    for operation, atom_id, version, status in _EFFECTS:
        try:
            with files.effect(operation):
                path = files.expected_path(atom_id, version, status)
                if operation == "status":
                    paths[0].rename(path)
                else:
                    with path.open("xb") as stream:
                        stream.write(files.marker.encode())
                paths.append(path)
                if outcome == "uncertain_effect" and operation == "copy":
                    raise TimeoutError("Synthetic missing write reply")
                files.confirm(atom_id, path, path.read_bytes())
        except TimeoutError:
            _require(outcome == "uncertain_effect", "Unexpected timeout")
    return paths


def _apply_synthetic_drift(paths, outcome):
    if outcome == "carrier_drift":
        paths[1].write_bytes(b"unrelated replacement text\n")
    elif outcome == "old_draft_reappeared":
        paths[0].write_bytes(b"unrelated replacement draft\n")


def _settlement_callbacks(outcome, paths, observed):
    def settled_present(ids):
        observed.append(("present", ids))
        _require(ids == _IDS, "Wrong Atom IDs queried before cleanup")
        if outcome == "uncertain_present":
            raise TimeoutError("Synthetic pre-cleanup read timeout")

    def settled_absent(ids):
        observed.append(("absent", ids))
        _require(ids == _IDS, "Wrong Atom IDs queried after cleanup")
        _require(
            not any(path.exists() for path in paths), "Carrier left behind"
        )
        if outcome == "uncertain_absent":
            raise TimeoutError("Synthetic post-cleanup read timeout")

    return settled_present, settled_absent


def _finish(files, outcome, paths, observed):
    settled_present, settled_absent = _settlement_callbacks(
        outcome, paths, observed
    )
    try:
        files.finish(
            settle_present=settled_present, settle_absent=settled_absent
        )
    except CanaryUnsettled:
        _require(outcome != "success", "Cleanup should have been verified")
    else:
        _require(
            outcome == "success", "Uncertain cleanup reported as verified"
        )


def _read_events(evidence):
    try:
        return [
            json.loads(line)["event"]
            for line in (evidence.directory / "events.jsonl")
            .read_text()
            .splitlines()
        ]
    except (OSError, KeyError, ValueError) as error:
        raise AssertionError("Expected readable per-run evidence") from error


def _assert_outcome(outcome, neighbors, paths, before, observed, events):
    _require(
        all(
            path.read_bytes() == b"pre-existing source\n" for path in neighbors
        ),
        "Cleanup changed a Project neighbor or archived carrier",
    )
    if outcome in {"success", "uncertain_absent"}:
        _require(
            observed == [("present", _IDS), ("absent", _IDS)],
            "Wrong read order",
        )
        _require(
            events.count("unlinked") == 3, "Expected exactly three unlinks"
        )
        _require(
            not any(path.exists() for path in paths), "Expected file absence"
        )
        _require(
            events[-1]
            == (
                "cleanup_verified"
                if outcome == "success"
                else "cleanup_unsettled"
            ),
            "Incorrect cleanup disposition",
        )
        return
    _require(
        "unlink_begin" not in events, "Cleanup began without full settlement"
    )
    _require(
        {path: path.read_bytes() for path in paths if path.exists()} == before,
        "Preflight failure did not preserve every candidate file",
    )
    _require("cleanup_verified" not in events, "Unexpected verified cleanup")
    _require(
        observed
        == ([] if outcome == "uncertain_effect" else [("present", _IDS)]),
        "Read settlement ran at the wrong time",
    )


def _control(workspace, number, outcome):
    root, owner, neighbors = _prepare_control(workspace, outcome)
    observed = []
    with Evidence(workspace, f"{number:032x}") as evidence:
        files = CanaryFiles(root, owner.parent, owner, evidence)
        paths = _perform_effects(files, outcome)
        _apply_synthetic_drift(paths, outcome)
        before = {path: path.read_bytes() for path in paths if path.exists()}
        _finish(files, outcome, paths, observed)
    _assert_outcome(
        outcome, neighbors, paths, before, observed, _read_events(evidence)
    )


def _csv_cleanup_control(workspace):
    root = workspace / "csv-control"
    result = root / ".anechoic_tmp/query_results/returned.csv"
    neighbor = root / ".anechoic_tmp/query_results/neighbor.csv"
    result.parent.mkdir(parents=True)
    result.write_text("name\r\nRenée\r\n", encoding="utf-8")
    neighbor.write_text("preserve\r\n", encoding="utf-8")
    with Evidence(workspace, f"{99:032x}") as evidence:
        cleanup = ConfirmedQueryFileCleanup(root, evidence)
        verified = result.read_bytes()
        cleanup.cleanup(result, verified)
    _require(not result.exists(), "Confirmed CSV result was not removed")
    _require(neighbor.read_bytes() == b"preserve\r\n", "CSV cleanup globbed a neighbor")


def main():
    with TemporaryDirectory(prefix="studio-canary-cleanup-") as work:
        workspace = Path(work).resolve(strict=True)
        _csv_cleanup_control(workspace)
        for number, outcome in enumerate(
            (
                "success",
                "uncertain_effect",
                "carrier_drift",
                "old_draft_reappeared",
                "uncertain_present",
                "uncertain_absent",
            )
        ):
            _control(workspace, number, outcome)
    print(
        "PASS disposable canary cleanup, Project preservation, and failure settlement"
    )


if __name__ == "__main__":
    main()
