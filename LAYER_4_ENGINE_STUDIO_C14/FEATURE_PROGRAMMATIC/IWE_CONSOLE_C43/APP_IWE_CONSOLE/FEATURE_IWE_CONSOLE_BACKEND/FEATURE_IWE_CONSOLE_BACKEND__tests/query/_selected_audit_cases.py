"""Exercise selected Workbench publication through the owned fixtures."""

import asyncio
from time import monotonic

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_publication_fixtures import (
    _INLINE,
    _carrier,
    _configure_graph,
    _project,
    _public_workbench,
)


async def _routed_native_audits(args, carrier, corrected):
    async with _public_workbench(args) as client:

        async def call(route, arguments):
            reply = await client.post(
                f"/anechoic/Example/api/{route}", json=arguments
            )
            assert reply.status_code == 200, (route, arguments, reply.text)
            return reply.json()

        async def run(sql):
            return await call("run", {"sql": sql, **_INLINE})

        await _check_native_summary(call, run)
        await _check_native_schema_audit(call, run, carrier, corrected)
        for target in (
            "atom_parse_issues",
            "atom_declared_carrier_issues",
            "atom_physical_carrier_issues",
            "mrt.issues_atoms",
        ):
            assert (await call("rebuild", {"target": target}))[
                "status"
            ] == "ready"
            assert (await run(f"SELECT * FROM {target}"))["rows"] == []


def public_c116_native_audits_and_summary(tmp_path, sealed, monkeypatch):
    monkeypatch.setenv("ANECHOIC_WORKBENCH_STORAGE", "memory")
    monkeypatch.setenv("ANECHOIC_JOURNAL_STORAGE", "files")
    for kernel in ("Current", "C115"):
        monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        control, args = _project(tmp_path / kernel, sealed)
        _configure_graph(control, args, False)
        first = _carrier(control, 2)
        corrected = first.read_text(encoding="utf-8")
        for carrier in (first, _carrier(control, 4)):
            text = carrier.read_text(encoding="utf-8")
            carrier.write_text(
                text.replace(
                    "REFERENCES: [AN-S-1]",
                    "REFERENCES: [AN-S-1], IS_REFERENCE: [AN-S-1]",
                ),
                encoding="utf-8",
            )
        asyncio.run(_routed_native_audits(args, first, corrected))


def public_c116_disabled_graph(tmp_path, sealed, monkeypatch):
    monkeypatch.setenv("ANECHOIC_WORKBENCH_STORAGE", "memory")
    monkeypatch.setenv("ANECHOIC_JOURNAL_STORAGE", "files")

    async def refusal(args):
        async with _public_workbench(args) as client:
            reply = await client.post(
                "/anechoic/Example/api/rebuild",
                json={"target": "realization_graph"},
            )
            assert reply.status_code == 400
            assert reply.json()["code"] == "value_error"
            assert reply.json()["error"] == "Realization Graph is disabled"

    for kernel in ("Current", "C115"):
        monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        control, args = _project(tmp_path / kernel, sealed)
        _configure_graph(control, args, False)
        asyncio.run(refusal(args))


async def _check_native_summary(call, run):
    summary = await run(
        'SELECT reference, "content.summary" FROM atoms '
        "WHERE reference IN ('AN-S-2', 'AN-S-4') ORDER BY reference"
    )
    assert summary["rows"] == [["AN-S-2", "Link"], ["AN-S-4", "Link"]]
    unsupported = await call(
        "check", {"sql": 'SELECT "content.claim" FROM atoms'}
    )
    assert unsupported["valid"] is False

    for alias in ("ops.live_runs", "ops.runtime_observations"):
        receipt = await call("rebuild", {"target": alias})
        assert receipt["status"] == "ready"
        assert (await run(f"SELECT * FROM {alias}"))["rows"] == []


async def _check_native_schema_audit(call, run, carrier, corrected):
    sql = (
        "SELECT reference, filename, observed FROM atom_schema_issues "
        "WHERE issue_category = 'undeclared_relation' ORDER BY reference"
    )
    retained = await run(sql)
    first = ["AN-S-2@1", carrier.name, "IS_REFERENCE"]
    other = ["AN-S-4@1", "AN-S-4-DES-SOLUTION--link.md", "IS_REFERENCE"]
    assert retained["rows"] == [first, other]
    carrier.write_text(corrected, encoding="utf-8")
    deadline = monotonic() + 20
    while True:
        page = await call(
            "page", {"query_id": retained["query_id"], **_INLINE}
        )
        if page["rows"] == [other]:
            break
        assert monotonic() < deadline, page
        await asyncio.sleep(0.1)

    receipt = await call("rebuild", {"target": "main.atom_schema_issues"})
    assert receipt["status"] == "ready"
    new_id = receipt["result_ids"][retained["query_id"]]
    assert new_id != retained["query_id"]
    assert (await call("page", {"query_id": new_id, **_INLINE}))["rows"] == [
        other
    ]
