"""Assert release Atom effects through the launched Studio MCP boundary."""

from contextlib import nullcontext
from functools import partial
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


def draft(root, result, marker, *, version, live_files=None, component=None):
    if live_files is None:
        source, path = source_file(root, result)
    else:
        source = result["source"]
        path = live_files.expected_path(source["atom_id"], version, "draft")
        if source["path"] != str(path.relative_to(root)):
            raise RuntimeError(
                "Draft reply did not name the exact canary carrier"
            )
    raw, header, body = carrier(path)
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
    if live_files is not None:
        if header["container"] != {"component": component}:
            raise RuntimeError("Draft file is not in the selected Component")
        live_files.confirm(atom_id, path, raw)
    return source, path


def await_revisions(call, expected, *, atom_ids=None):
    selected = probed_atoms(
        (row[0] for row in expected) if atom_ids is None else atom_ids
    )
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
                "Expected complete inline revision rows for the selected Project"
            )
        if len(rows) == len(expected) and all(row in rows for row in expected):
            return
        sleep(1)
    raise RuntimeError(
        "Expected revisions did not reach the committed publication; no write replayed"
    )


def _effect_context(live_files, operation):
    return (
        live_files.effect(operation)
        if live_files is not None
        else nullcontext()
    )


def _call(
    request,
    sequence,
    stage1_cases,
    name,
    arguments,
    *,
    generated=False,
    read_budget=None,
):
    if stage1_cases is not None:
        if generated:
            case = stage1_cases.next_case()
            if case is None:
                raise RuntimeError("Generated Stage 1 trace has no row to invoke")
            name = stage1_cases.dispatch(case, arguments)
        elif name != "query_run" or read_budget is None:
            raise RuntimeError(
                "Generated Stage 1 dispatch is missing its generated row"
            )
    result = rpc_result(
        request(
            "tools/call",
            number=next(sequence),
            read_budget=read_budget,
            params={"name": name, "arguments": arguments},
        ),
        name,
    )
    payload = result.get("structuredContent")
    if result.get("isError", False) or not isinstance(payload, dict):
        raise RuntimeError(f"{name} did not settle successfully")
    return payload


def _settle(call, live_files, expected, *, ids=None):
    await_revisions(call, expected, atom_ids=ids)
    if live_files is not None:
        live_files.evidence.record(
            "publication_verified", revisions=expected, atom_ids=ids
        )


def _change_status(
    root,
    call,
    effect,
    atom_id,
    old_path,
    marker,
    *,
    component,
    live_files,
    stage1_cases,
):
    with effect("status"):
        ready = call(
            STATUS,
            {"atom_id": atom_id, "version": 1, "target_status": "ready"},
            generated=stage1_cases is not None,
        )
        if ready != {"ref_id": f"{atom_id}@1"} or old_path.exists():
            raise RuntimeError(
                "Status change did not settle the expected move"
            )
        if live_files is None:
            (ready_path,) = (root / "_anechoic_anechoic").rglob(
                f"{atom_id}-*.md"
            )
        else:
            ready_path = live_files.expected_path(atom_id, 1, "ready")
        ready_bytes, ready_header, ready_body = carrier(ready_path)
        if (
            ready_header["atom_id"],
            ready_header["state"]["status"],
            ready_header["state"]["version"],
        ) != (atom_id, "ready", 1):
            raise RuntimeError("Moved carrier does not match the Ready reply")
        if marker not in ready_body:
            raise RuntimeError("Status change lost the authored content")
        if live_files is not None:
            if ready_header["container"] != {"component": component}:
                raise RuntimeError(
                    "Ready file is not in the selected Component"
                )
            live_files.confirm(atom_id, ready_path, ready_bytes)
    return ready, ready_path, ready_bytes


def _revise_atom(
    root,
    call,
    effect,
    atom_id,
    ready,
    ready_path,
    ready_bytes,
    marker,
    *,
    component,
    live_files,
    stage1_cases,
):
    with effect("revise"):
        revised, revised_path = draft(
            root,
            call(
                CREATE,
                {"atom_id": ready["ref_id"]},
                generated=stage1_cases is not None,
            ),
            marker,
            version=2,
            live_files=live_files,
            component=component,
        )
        if (
            revised["atom_id"] != atom_id
            or revised_path == ready_path
            or ready_path.read_bytes() != ready_bytes
        ):
            raise RuntimeError(
                "Revision did not preserve the exact source and Atom ID"
            )
    return revised_path


def _copy_atom(
    root,
    call,
    effect,
    atom_id,
    ready,
    ready_path,
    ready_bytes,
    revised_path,
    marker,
    *,
    component,
    live_files,
    stage1_cases,
):
    with effect("copy"):
        copied, copied_path = draft(
            root,
            call(
                CREATE,
                {"atom_id": ready["ref_id"], "copy": True},
                generated=stage1_cases is not None,
            ),
            marker,
            version=1,
            live_files=live_files,
            component=component,
        )
        if (
            copied["atom_id"] == atom_id
            or copied_path in (ready_path, revised_path)
            or ready_path.read_bytes() != ready_bytes
        ):
            raise RuntimeError(
                "Copy did not preserve its source and allocate a distinct Atom ID"
            )
    return copied


def check_atom_effects(
    root, request, *, component="C14", live_files=None, stage1_cases=None
):
    sequence = count(10)
    marker = (
        live_files.marker
        if live_files is not None
        else f"Studio local release probe {uuid4().hex}"
    )
    if live_files is not None and root != live_files.root:
        raise ValueError(
            "Live canary Project differs from the smoke session mount"
        )

    effect = partial(_effect_context, live_files)
    call = partial(_call, request, sequence, stage1_cases)
    settle = partial(_settle, call, live_files)

    state = {}
    while stage1_cases is None or stage1_cases.next_case() is not None:
        variant = (
            None
            if stage1_cases is None
            else stage1_cases.next_case()["input_variant"]
        )
        if variant in (None, "authoring.create"):
            with effect("create"):
                created, old_path = draft(
                    root,
                    call(CREATE, {"header": {"atom_family": "SPEC", "container": {"component": component}, "tier": 1, "context": {"template": "decision", "viewpoint": "SPEC"}}, "summary": marker, "content": f"## Decision\n\n{marker}\n\n## Details\n\nTemporary release probe.\n"}, generated=stage1_cases is not None),
                    marker, version=1, live_files=live_files, component=component,
                )
            state.update(atom_id=created["atom_id"], old_path=old_path)
            settle([[state["atom_id"], 1, "draft"]])
        elif variant == "status.change":
            state["ready"], state["ready_path"], state["ready_bytes"] = _change_status(
                root, call, effect, state["atom_id"], state["old_path"], marker,
                component=component, live_files=live_files, stage1_cases=stage1_cases,
            )
            state["original"] = [state["atom_id"], 1, "ready"]
            settle([state["original"]])
        elif variant == "authoring.derived_revision":
            state["revised_path"] = _revise_atom(
                root, call, effect, state["atom_id"], state["ready"], state["ready_path"],
                state["ready_bytes"], marker, component=component, live_files=live_files,
                stage1_cases=stage1_cases,
            )
            settle([state["original"], [state["atom_id"], 2, "draft"]])
        elif variant == "authoring.derived_copy":
            state["copied"] = _copy_atom(
                root, call, effect, state["atom_id"], state["ready"], state["ready_path"],
                state["ready_bytes"], state["revised_path"], marker, component=component,
                live_files=live_files, stage1_cases=stage1_cases,
            )
            expected = [state["original"], [state["atom_id"], 2, "draft"], [state["copied"]["atom_id"], 1, "draft"]]
            if live_files is None:
                settle(expected)
            else:
                live_files.finish(
                    settle_present=lambda ids, expected=expected: settle(expected, ids=ids),
                    settle_absent=lambda ids: settle([], ids=ids),
                )
        else:
            raise RuntimeError(f"No lifecycle oracle for generated variant: {variant}")
        if stage1_cases is not None:
            stage1_cases.verified_effect()
        if stage1_cases is None:
            break
    if "copied" not in state:
        raise RuntimeError("Generated Stage 1 lifecycle trace omitted the copy receipt")
    print("PASS Studio MCP generated lifecycle effects and publication")
    return frozenset((state["atom_id"], state["copied"]["atom_id"]))
