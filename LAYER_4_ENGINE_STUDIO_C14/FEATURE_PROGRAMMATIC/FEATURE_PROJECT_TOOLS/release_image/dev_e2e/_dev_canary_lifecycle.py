"""Exercise Atom Lifecycle tools on disposable records."""

from ._dev_canary_fixtures import RELATION

_CONTAINER = {"component": "C00"}
_AXIOM = "\n## Summary\n\nDev E2E Canary Axiom\n"
_TASK = "\n## Summary\n\nDev E2E Canary Task\n"
_ASSET = "\n## Summary\n\nDev E2E Canary Work Log\n"


def _target(ref, version=1):
    return {"ref_id": ref, "version": version}


async def exercise_lifecycle(run_case, call, selection, drafts):
    prefix = selection["project_prefix"]
    for family, ref, body, predecessor in drafts:
        await run_case(
            f"edit-{family.lower()}-draft",
            _edit_draft,
            call,
            family,
            ref,
            body,
            predecessor,
        )
    await run_case("spec-revisions", _spec, call, prefix)
    await run_case("spec-archive", _archive_spec_draft, call)
    await run_case("ticket-status", _ticket, call, prefix)
    await run_case("direct-ticket-status", _direct_ticket, call)
    await run_case("work-log", _asset, call, prefix)


async def _asset(call, prefix):
    asset = await call(
        "atom_lifecycle_create_asset",
        newAtom={
            "template": "work_log",
            "container": _CONTAINER,
            "body": _ASSET,
        },
    )
    reference = asset.get("artifact", {}).get("atom_id", f"{prefix}-T-0")
    body = _ASSET + "\nCanary update.\n"
    updated = await call(
        "atom_lifecycle_direct_update",
        case="Current Ticket Asset accepts an in-place body edit",
        target=_target(reference),
        changes={"body": body},
    )
    if updated:
        await call(
            "iwe_console_atom_document",
            ref_id=reference,
            expected={"body": body},
        )


async def _edit_draft(call, family, ref, body, predecessor):
    relation = {"type": RELATION, "ref_id": predecessor}
    original = await call(
        "iwe_console_atom_document",
        ref_id=ref,
        expected={"body": body, "authored_relations": [relation]},
    )
    for field, value in (
        ("container", {"atom": predecessor}),
        ("concern", predecessor),
        ("relations", {RELATION: [predecessor]}),
    ):
        await call(
            "atom_lifecycle_update",
            case=f"{family} refuses {field} edit",
            target=_target(ref),
            changes={field: value},
            refused_field="changes",
        )
    edited_body = body + "\nCanary content edit.\n"
    updated = await call(
        "atom_lifecycle_update",
        case=f"{family} edits content and removes one relation",
        target=_target(ref),
        changes={"body": edited_body, "removeRelations": [relation]},
        **(
            {"expectedUpdatedAt": original["updated_at"]}
            if original.get("updated_at")
            else {}
        ),
    )
    if updated:
        await call(
            "iwe_console_atom_document",
            ref_id=ref,
            expected={
                "body": edited_body,
                "authored_relations": None,
                "status": "draft",
                "version": 1,
            },
        )
        await _change_summary(call, family, ref, edited_body)


async def _change_summary(call, family, ref, body):
    renamed = body.replace("editable Draft", "renamed Draft", 1)
    updated = await call(
        "atom_lifecycle_update",
        case=f"{family} Draft Summary changes in place",
        target=_target(ref),
        changes={"body": renamed},
    )
    if updated:
        artifact = updated["artifact"]
        if artifact["ref_id"] != ref or artifact["version"] != 1:
            raise RuntimeError(f"{family} Draft identity changed during save")
        await call(
            "iwe_console_atom_document",
            ref_id=ref,
            expected={"body": renamed, "status": "draft", "version": 1},
        )


async def _change_status(call, reference, status):
    changed = await call(
        "atom_lifecycle_change_status",
        case=f"{reference} changes status to {status}",
        target=_target(reference),
        targetStatus=status,
    )
    if changed:
        await _read_ticket_status(call, reference, status)


async def _read_ticket_status(call, reference, status):
    literal = reference.replace("'", "''")
    await call(
        "query_run",
        case=f"{reference} reads back {status} at Version 1",
        sql=(
            'SELECT "header.state.status", "header.state.version" '
            f"FROM atoms WHERE reference = '{literal}'"
        ),
        result_delivery="inline",
        result_format="json_matrix",
        expected={"rows": [[status, 1]]},
    )


async def _ticket(call, prefix):
    draft = await call(
        "atom_lifecycle_create_draft",
        newAtom={"template": "task", "container": _CONTAINER, "body": _TASK},
    )
    saved = draft.get("savedDraft", {})
    ref = saved.get("ref_id", f"{prefix}-T-0@1-draft")
    published = await call(
        "atom_lifecycle_promote_draft",
        target=_target(ref),
        targetStatus="backlog",
    )
    if published:
        artifact = published["artifact"]
        stage = artifact["status"].lower().replace(" ", "_")
        next_status = {"backlog": "in_queue", "in_queue": "active"}[stage]
        await _change_status(call, artifact["atom_id"], next_status)


async def _direct_ticket(call):
    created = await call(
        "atom_lifecycle_create_update_atom",
        header={
            "atom_family": "TKT",
            "container": _CONTAINER,
            "context": {"template": "task"},
            "priority": 2,
        },
        summary="Dev E2E Canary Direct Task",
    )
    if not created:
        return
    draft = created["source"]
    current = draft
    for status in ("in_queue", "active"):
        result = await call(
            "atom_lifecycle_change_atom_status",
            case=f"Direct Ticket transition to {status}",
            atom_id=current["ref_id"],
            target_status=status,
        )
        if not result:
            return
        current = result["source"]["saved"]
        if (current["atom_id"], current["version"], current["status"]) != (
            draft["atom_id"],
            1,
            status,
        ):
            raise RuntimeError(
                "Direct Ticket transition returned another revision"
            )
        await _read_ticket_status(call, current["atom_id"], status)


async def _spec(call, prefix):
    draft = await call(
        "atom_lifecycle_create_draft",
        newAtom={
            "template": "axiom",
            "container": _CONTAINER,
            "viewpoint": "SPEC",
            "body": _AXIOM,
        },
    )
    saved = draft.get("savedDraft", {})
    ref = saved.get("ref_id", f"{prefix}-S-0@1-draft")
    if saved:
        await call("query_template", template="get_atom_state", reference=ref)
    promoted = await call(
        "atom_lifecycle_promote_draft",
        target=_target(ref),
        targetStatus="active",
    )
    artifact = promoted.get("artifact", {})
    current = artifact.get("atom_id", f"{prefix}-S-0")
    if artifact:
        await _spec_ready_edit(call, current)


async def _archive_spec_draft(call):
    created = await call(
        "atom_lifecycle_create_draft",
        newAtom={
            "template": "axiom",
            "container": _CONTAINER,
            "viewpoint": "SPEC",
            "body": _AXIOM.replace("Canary Axiom", "Canary Discarded Axiom"),
        },
    )
    if not created:
        return
    draft = created["savedDraft"]
    archived = await call(
        "atom_lifecycle_archive", target=_target(draft["ref_id"])
    )
    if archived:
        archived_ref = archived["artifact"]["ref_id"]
        await call(
            "atom_lifecycle_change_status",
            case="Archived Spec refuses a status change",
            target=_target(archived_ref),
            targetStatus="active",
            refused_field="target",
        )


async def _spec_ready_edit(call, current):
    revision = await call(
        "atom_lifecycle_create_draft", sourceCurrent=_target(current)
    )
    if not revision:
        return
    draft = revision["savedDraft"]
    body = _AXIOM.replace("Canary Axiom", "Canary Revised Axiom")
    await call(
        "atom_lifecycle_update",
        target=_target(draft["ref_id"], draft["version"]),
        changes={"body": body},
    )
    ready = await call(
        "atom_lifecycle_promote_draft",
        case="A newer Ready Spec preserves the Active revision",
        target=_target(draft["ref_id"], draft["version"]),
        targetStatus="ready",
    )
    if not ready:
        return
    staged = ready["artifact"]
    await call(
        "iwe_console_atom_document",
        ref_id=current,
        expected={"status": "active", "version": 1, "body": _AXIOM},
    )
    await call(
        "iwe_console_atom_document",
        ref_id=staged["ref_id"],
        expected={
            "status": "ready",
            "version": draft["version"],
            "body": body,
        },
    )
    edited_body = body + "\nEdited through a Draft.\n"
    staged = await _replace_ready(call, staged, edited_body)
    if staged:
        await _activate_renamed_spec(call, current, staged, edited_body)


async def _replace_ready(call, staged, body):
    revision = await call(
        "atom_lifecycle_create_draft",
        case="Open a Draft from the exact Ready revision",
        sourceCurrent=_target(staged["ref_id"], staged["version"]),
    )
    if not revision:
        return None
    draft = revision["savedDraft"]
    updated = await call(
        "atom_lifecycle_update",
        target=_target(draft["ref_id"], draft["version"]),
        changes={"body": body},
    )
    if not updated:
        return None
    result = await call(
        "atom_lifecycle_promote_draft",
        case="Replace the sole Ready revision with its edited Draft",
        target=_target(draft["ref_id"], draft["version"]),
        targetStatus="ready",
    )
    if result:
        await call(
            "iwe_console_atom_document",
            ref_id=staged["ref_id"],
            expected={"status": "archived"},
        )
        return result["artifact"]


async def _activate_renamed_spec(call, current, staged, body):
    activated = await call(
        "atom_lifecycle_change_status",
        case="A renamed Ready Spec receives a new ID at activation",
        target=_target(staged["ref_id"], staged["version"]),
        targetStatus="active",
    )
    if activated:
        active = activated["artifact"]
        if active["atom_id"] == current or active["version"] != 1:
            raise RuntimeError(
                "Renamed SPEC activation must create a new Atom"
            )
        await call(
            "iwe_console_atom_document",
            ref_id=active["ref_id"],
            expected={"status": "active", "body": body},
        )
        await call(
            "iwe_console_atom_document",
            ref_id=f"{current}@1",
            expected={"status": "archived", "body": _AXIOM},
        )
