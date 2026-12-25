"""Install exact regular Canon rosters with distinct native C202 grants."""

import argparse
from dataclasses import replace
from pathlib import Path

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.declarations import (
    owner_catalog,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.schema_setup__shared import (
    CANON_TABLES,
    OwnerSetup,
    prepare_owned_schema,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    SPEC,
    native_projection_project,
)


def grants(scope):
    def context(owner, operation):
        return AdmissionContext(
            scope.project,
            scope.runtime,
            scope.instance_id,
            "project",
            "storage",
            "project-db",
            operation,
            f"{owner}/{operation}",
            original_component=owner,
        )

    for owner in CANON_TABLES:
        yield (
            context(owner, "open_write"),
            "RW",
            (BatchAdmissionContext(**vars(context(owner, "prepare_schema"))),),
        )
    yield context("C201", "open_read"), "RO", (context("C201", "read_sql"),)


def install(scope, adapter):
    plans = []
    for opening, mode, (grant,) in grants(scope):
        if mode == "RO":
            continue
        if not isinstance(grant, BatchAdmissionContext):
            raise AssertionError("Expected an issued schema batch grant")
        owner = opening.original_component
        catalog = owner_catalog(SPEC.parent, owner, regular_canon=True)
        writer = adapter(opening)
        handle = writer.open_write(f"{owner}/open")
        setup = OwnerSetup(writer, handle, grant, catalog, catalog.basis)
        receipt = prepare_owned_schema(setup, owner)
        assert (
            receipt.owner == owner
            and receipt.writer == handle
            and receipt.transaction_id == f"{owner}/schema"
        )
        assert receipt.commit_id and set(receipt.tables) == CANON_TABLES[owner]
        plans.append(setup)
    return plans


def rejects(setup):
    try:
        prepare_owned_schema(setup, "refuse")
    except ValueError:
        return
    raise AssertionError(
        f"Unexpected schema setup acceptance: {setup.catalog.owner}"
    )


def check(binary):
    with native_projection_project(binary, None, extra_grants=grants) as (
        _,
        scope,
        _,
        _,
        adapter,
    ):
        plans = install(scope, adapter)
        for current, neighbor in zip(
            plans, plans[1:] + plans[:1], strict=True
        ):
            rejects(
                replace(
                    current,
                    catalog=neighbor.catalog,
                    expected_basis=neighbor.catalog.basis,
                )
            )
            rejects(replace(current, grant=neighbor.grant))
            rejects(replace(current, writer=neighbor.writer))
        opening, _, (read,) = tuple(grants(scope))[-1]
        readonly = adapter(opening)
        handle = readonly.open_read("verify-rosters")
        result = readonly.read_sql(
            handle,
            "verify-visible",
            "SELECT table_name FROM duckdb_tables() "
            "WHERE schema_name = 'canon' ORDER BY table_name",
            context=read,
        )
        expected = sorted(
            name.removeprefix("canon.")
            for tables in CANON_TABLES.values()
            for name in tables
        )
        assert [row[0] for row in result["data"]["rows"]] == expected
        assert len(expected) == len(set(expected)) == 15
    print(
        "PASS three native owner-scoped Canon setup receipts, 15 tables, and foreign-roster/grant/handle refusals"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    check(parser.parse_args().binary.resolve(strict=True))
