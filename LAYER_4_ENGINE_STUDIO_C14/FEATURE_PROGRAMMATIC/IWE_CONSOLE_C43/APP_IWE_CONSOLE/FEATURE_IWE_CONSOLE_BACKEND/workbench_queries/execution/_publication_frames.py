"""Encode the observation and Graph frames sent in a C115 publication."""

import json
from base64 import b64encode
from hashlib import sha256

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import KernelWriteError

_GRAPH_CHUNK_BYTES = 1024 * 1024


def _encode_fact(record):
    return (
        json.dumps(
            record, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        )
        + "\n"
    ).encode("utf-8")


def observation_frames(receipt):
    watcher_mode, watcher = receipt.get("watcher", (None, ()))
    yield _encode_fact(
        (
            "publication_facts",
            {
                "watcher": watcher_mode,
                "live_runs": "live_runs" in receipt,
                "runtime_diagnostics": "runtime_diagnostics" in receipt,
                "audit_roles": [],
            },
        )
    )
    for row in watcher:
        yield _encode_fact(("change_log", row))
    for role in ("live_runs", "runtime_diagnostics"):
        for row in receipt.get(role, ()):
            yield _encode_fact((role, row))
    yield _encode_fact(("publication_facts_end", None))


def _terminated_graph_pieces(pieces):
    finished = False
    for piece in pieces:
        if not piece:
            continue
        if finished or piece.find(b"\n", 0, len(piece) - 1) != -1:
            raise KernelWriteError("Unexpected trailing Graph capture bytes")
        finished = piece.endswith(b"\n")
        yield piece
    if not finished:
        raise KernelWriteError("Incomplete Graph capture response")


def graph_chunks(pieces):
    pending = bytearray()
    digest = sha256()
    byte_count = 0
    ordinal = 0

    def record():
        return _encode_fact(
            (
                "graph_chunk",
                {
                    "ordinal": ordinal,
                    "data": b64encode(pending).decode("ascii"),
                },
            )
        )

    for piece in _terminated_graph_pieces(pieces):
        digest.update(piece)
        byte_count += len(piece)
        remaining = memoryview(piece)
        while remaining:
            length = min(len(remaining), _GRAPH_CHUNK_BYTES - len(pending))
            pending.extend(remaining[:length])
            remaining = remaining[length:]
            if len(pending) == _GRAPH_CHUNK_BYTES:
                yield record()
                pending.clear()
                ordinal += 1
    if pending:
        yield record()
        ordinal += 1
    yield _encode_fact(
        (
            "graph_end",
            {
                "chunk_count": ordinal,
                "byte_count": byte_count,
                "sha256": digest.hexdigest(),
            },
        )
    )
