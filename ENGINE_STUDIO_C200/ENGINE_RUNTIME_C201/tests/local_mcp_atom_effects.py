"""Assert release Atom effects at the launched MCP boundary on a disposable Project."""

from itertools import count
from pathlib import Path
from time import monotonic, sleep
from uuid import uuid4

import yaml

from .orbstack_mcp_smoke import CREATE, STATUS, probed_atoms, rpc_result


def source_file(root, result):
    source = result["source"]
    relative = Path(source["path"])
    if relative.is_absolute():
        raise RuntimeError("Expected a Project-relative Atom source")
    path = root / relative
    control = root / "_anechoic_anechoic"
    if (
        path.resolve(strict=True) != path
        or not path.is_relative_to(control)
        or not path.is_file()
    ):
        raise RuntimeError(
            "Atom source is outside the disposable control tree"
        )
    return source, path


def carrier(path):
    raw = path.read_bytes()
    first, header, body = raw.decode("utf-8").split("---\n", 2)
    if first:
        raise RuntimeError("Expected an Atom front matter block")
    return raw, yaml.safe_load(header), body


def draft(root, result, marker, *, version):
    source, path = source_file(root, result)
    _, header, body = carrier(path)
    atom_id = source["atom_id"]
    if (source["status"], source["version"], source["ref_id"]) != (
        "draft",
        version,
        f"{atom_id}@{version}-draft",
    ):
        raise RuntimeError("Unexpected Draft identity in owner reply")
    if (
        header["atom_id"],
        header["state"]["status"],
        header["state"]["version"],
    ) != (atom_id, "draft", version):
        raise RuntimeError("Retained Atom file does not match the Draft reply")
    if marker not in body:
        raise RuntimeError("New Draft does not contain the requested content")
    return source, path


def await_revisions(call, expected):
    selected = probed_atoms(row[0] for row in expected)
    sql = f'SELECT "Header.Identity.ID", "Header.Revision.version", "Header.Revision.status" {selected}'
    deadline = monotonic() + 15
    while (remaining := deadline - monotonic()) > 0:
        result = call(
            "query_run",
            {"sql": sql, "result_format": "json_matrix"},
            read_budget=remaining,
        )
        rows = result.get("rows")
        if (
            not isinstance(rows, list)
            or result.get("has_more") is not False
            or any(not isinstance(row, list) or len(row) != 3 for row in rows)
        ):
            raise RuntimeError(
                "Expected complete revision rows for the disposable Project"
            )
        if len(rows) == len(expected) and all(row in rows for row in expected):
            return
        sleep(1)
    raise RuntimeError(
        "Expected revisions did not reach the committed publication; no write replayed"
    )


def check_atom_effects(root, request):
    sequence = count(10)
    marker = f"Studio local release probe {uuid4().hex}"

    def call(name, arguments, *, read_budget=None):
        result = rpc_result(
            request(
                "tools/call",
                number=next(sequence),
                read_budget=read_budget,
                params={
                    "name": name,
                    "arguments": arguments,
                },
            ),
            name,
        )
        payload = result.get("structuredContent")
        if result.get("isError", False) or not isinstance(payload, dict):
            raise RuntimeError(f"{name} did not settle successfully")
        return payload

    created, old_path = draft(
        root,
        call(
            CREATE,
            {
                "header": {
                    "atom_family": "SPEC",
                    "container": {"component": "C14"},
                    "tier": 1,
                    "context": {"template": "decision", "viewpoint": "SPEC"},
                },
                "summary": marker,
                "content": f"## Decision\n\n{marker}\n\n## Details\n\nDisposable Project only.\n",
            },
        ),
        marker,
        version=1,
    )
    atom_id = created["atom_id"]
    await_revisions(call, [[atom_id, 1, "draft"]])
    ready = call(
        STATUS, {"atom_id": atom_id, "version": 1, "target_status": "ready"}
    )
    if ready != {"ref_id": f"{atom_id}@1"} or old_path.exists():
        raise RuntimeError("Status change did not settle the expected move")
    (ready_path,) = (root / "_anechoic_anechoic").rglob(f"{atom_id}-*.md")
    ready_bytes, ready_header, ready_body = carrier(ready_path)
    if (
        ready_header["atom_id"],
        ready_header["state"]["status"],
        ready_header["state"]["version"],
    ) != (atom_id, "ready", 1):
        raise RuntimeError("Moved carrier does not match the Ready reply")
    if marker not in ready_body:
        raise RuntimeError("Status change lost the authored content")
    original = [atom_id, 1, "ready"]
    await_revisions(call, [original])
    revised, revised_path = draft(
        root, call(CREATE, {"atom_id": ready["ref_id"]}), marker, version=2
    )
    if (
        revised["atom_id"] != atom_id
        or revised_path == ready_path
        or ready_path.read_bytes() != ready_bytes
    ):
        raise RuntimeError(
            "Revision did not preserve the exact source and Atom ID"
        )
    copied, copied_path = draft(
        root,
        call(CREATE, {"atom_id": ready["ref_id"], "copy": True}),
        marker,
        version=1,
    )
    if (
        copied["atom_id"] == atom_id
        or copied_path in (ready_path, revised_path)
        or ready_path.read_bytes() != ready_bytes
    ):
        raise RuntimeError(
            "Copy did not preserve its source and allocate a distinct Atom ID"
        )
    print(
        "PASS Studio MCP file effects; waiting for committed revisions",
        flush=True,
    )
    await_revisions(
        call,
        [original, [atom_id, 2, "draft"], [copied["atom_id"], 1, "draft"]],
    )
    print(
        "PASS Studio MCP create, status, revision and copy file and publication effects"
    )
    return frozenset((atom_id, copied["atom_id"]))
