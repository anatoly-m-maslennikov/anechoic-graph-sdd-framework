"""Exercise direct Atom Lifecycle Tools on disposable carriers."""

from ._dev_canary_fixtures import RELATION

_CREATE = "atom_lifecycle_create_update_atom"
_CHANGE = "atom_lifecycle_change_atom_status"
_AX = {
    "atom_family": "SPEC",
    "container": {"component": "C00"},
    "context": {"template": "axiom", "lens": "SPEC"},
    "tier": 0,
}
_AXIOM = "\n## Summary\n\nDev E2E Canary Axiom\n"


async def exercise_lifecycle(run_case, call, drafts):
    for family, ref, body, predecessor in drafts:
        await run_case(
            f"edit-{family.lower()}-draft",
            _edit_draft,
            call,
            ref,
            body,
            predecessor,
        )
    await run_case("spec-revisions", _spec, call)
    await run_case("spec-archive", _archive_spec_draft, call)
    await run_case("ticket-status", _ticket, call)
    await run_case("draft-epic-child", _draft_epic_child, call)
    await run_case("work-log", _asset, call)


async def _draft(call, header, **data):
    reply = await call(_CREATE, header=header, **data)
    return reply.get("source") if reply else None


async def _change(call, ref, target, **checks):
    reply = await call(_CHANGE, atom_id=ref, target_status=target, **checks)
    return reply.get("source") if reply else None


async def _asset(call):
    body = "\n## Summary\n\nDev E2E Canary Work Log\n"
    draft = await _draft(
        call,
        _ticket_header("work_log"),
        content=body,
    )
    if not draft:
        return
    published = await _change(call, draft["ref_id"], "active")
    if not published:
        return
    saved = published["saved"]
    revised = body + "\nCanary update.\n"
    updated = await call(
        _CREATE,
        case="Edit Current Work Log in place",
        atom_id=saved["ref_id"],
        edit=True,
        content=revised,
        expected_updated_at=saved["updated_at"],
    )
    if updated:
        source = updated["source"]
        if (source["ref_id"], source["path"]) != (
            saved["ref_id"],
            saved["path"],
        ):
            raise RuntimeError("Current Asset edit changed its carrier")
        await _document(
            call, source["ref_id"], body=revised, status="active", version=1
        )


async def _document(call, ref, **expected):
    return await call(
        "iwe_console_atom_document", ref_id=ref, expected=expected
    )


async def _edit_draft(call, ref, body, predecessor):
    relation = {"type": RELATION, "ref_id": predecessor}
    original = await _document(
        call, ref, body=body, authored_relations=[relation]
    )
    await call(
        _CREATE,
        case="An exact Draft refuses an authored State edit",
        atom_id=ref,
        edit=True,
        header={"state": {"version": 4}},
        refused_field="header",
    )
    edited = body.replace("editable Draft", "renamed Draft", 1)
    edited += "\nCanary content edit.\n"
    updated = await call(
        _CREATE,
        atom_id=ref,
        edit=True,
        content=edited,
        remove_relations=[relation],
        expected_updated_at=original.get("updated_at"),
    )
    if updated:
        if updated["source"]["ref_id"] != ref:
            raise RuntimeError("Editing a Draft changed its identity")
        await _document(
            call,
            ref,
            body=edited,
            authored_relations=None,
            status="draft",
            version=1,
        )


def _ticket_header(template, owner=None):
    return {
        "atom_family": "TKT",
        "container": {"atom": owner} if owner else {"component": "C00"},
        "context": {"template": template},
        "priority": 2,
    }


async def _read_ticket_status(call, saved):
    ref = saved["ref_id"].replace("'", "''")
    await call(
        "query_run",
        case=f"{ref} reads back as {saved['status']}",
        sql=(
            'SELECT "header.state.status", "header.state.version" FROM atoms '
            "WHERE reference = (SELECT reference FROM native_references "
            f"WHERE exact_ref = '{ref}')"
        ),
        result_delivery="inline",
        result_format="json_matrix",
        expected={"rows": [[saved["status"], saved["version"]]]},
    )


async def _ticket(call):
    draft = await _draft(
        call, _ticket_header("task"), summary="Dev E2E Canary Task"
    )
    if not draft:
        return
    source = draft
    for status in ("in_queue", "active"):
        result = await _change(call, source["ref_id"], status)
        if not result:
            return
        source = result["saved"]
        if (source["atom_id"], source["version"], source["status"]) != (
            draft["atom_id"],
            1,
            status,
        ):
            raise RuntimeError("Ticket transition returned another revision")
        await _read_ticket_status(call, source)


async def _draft_epic_child(call):
    epic = await _draft(
        call,
        _ticket_header("epic"),
        summary="Dev E2E Canary Draft Epic",
    )
    if not epic:
        return
    child = await _draft(
        call,
        _ticket_header("task", epic["atom_id"]),
        summary="Dev E2E Canary Draft Epic child",
    )
    if child:
        from pathlib import PurePosixPath

        companion = PurePosixPath(epic["path"]).with_suffix("")
        if PurePosixPath(child["path"]).parent != companion / "01_draft":
            raise RuntimeError(
                "Draft Task is outside the Epic companion directory"
            )
        await _read_ticket_status(call, child)
        await call(
            "query_run",
            case="Exact Draft Task reads back with its Draft Epic owner",
            sql=(
                'SELECT "header.container.atom", "header.state.status", '
                '"header.state.version" FROM atoms '
                f"WHERE reference = '{child['ref_id']}'"
            ),
            result_delivery="inline",
            result_format="json_matrix",
            expected={"rows": [[epic["atom_id"], "draft", 1]]},
        )


async def _archive_spec_draft(call):
    draft = await _draft(call, _AX, summary="Dev E2E Canary Discarded Axiom")
    if draft:
        archived = await _change(call, draft["ref_id"], "archived")
        if archived:
            await _change(
                call,
                archived["saved"]["ref_id"],
                "active",
                case="Archived SPEC refuses activation",
                refused_field="atom_id",
            )


async def _spec(call):
    created = await _draft(call, _AX, content=_AXIOM)
    if not created:
        return
    result = await _change(call, created["ref_id"], "active")
    if not result:
        return
    current = result["saved"]
    body = _AXIOM.replace("Canary Axiom", "Canary Revised Axiom")
    staged = await _ready_revision(call, current["ref_id"], body)
    if not staged:
        return
    await _document(
        call, current["ref_id"], status="active", version=1, body=_AXIOM
    )
    await _document(call, staged["saved"]["ref_id"], status="ready", body=body)

    edited = body + "\nEdited through a Draft.\n"
    newer = await _ready_revision(call, staged["saved"]["ref_id"], edited)
    if not newer:
        return
    await _archived_predecessor(call, newer, staged["saved"]["ref_id"])
    result = await _change(call, newer["saved"]["ref_id"], "active")
    if result:
        active = result["saved"]
        if active["atom_id"] == current["atom_id"] or active["version"] != 1:
            raise RuntimeError(
                "Renamed SPEC activation must create a new Atom"
            )
        await _document(call, active["ref_id"], status="active", body=edited)
        await _archived_predecessor(call, result, current["ref_id"])


async def _ready_revision(call, ref, body):
    revision = await call(_CREATE, atom_id=ref, content=body)
    if revision:
        return await _change(call, revision["source"]["ref_id"], "ready")
    return None


async def _archived_predecessor(call, receipt, ref):
    archived = next(
        effect
        for effect in receipt["effects"]
        if effect["from_ref"] == ref and effect["status"] == "archived"
    )
    await _document(call, archived["ref_id"], status="archived")
