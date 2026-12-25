"""Check production startup grant issuance against the native C202 process."""

import argparse
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    BatchAdmissionContext,
)

from ...LIBRARIES.schema_setup.declarations import active_ddl, reflected
from ...LIBRARIES.schema_setup.schema_setup__shared import (
    OWNED_TABLES,
    OwnerCatalog,
    OwnerSetup,
    prepare_owned_schema,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)
from .._live_admission import LiveProjectAdmission
from ..live_project_owner import LiveProjectOwner
from ..startup_grants import issue_startup_grants
from .startup_release_cases import generate


def _generated_case(root, artifact):
    raw = artifact.read_bytes()
    expected = (json.dumps(generate(root), sort_keys=True, separators=(",", ":")) + "\n").encode()
    if raw != expected:
        raise ValueError("Native startup case artifact is stale or not Active-Spec generated")
    case = json.loads(raw)["cases"][0]
    return case["owner_roster"]


def _catalog(atoms, owner):
    catalog = OwnerCatalog(owner, active_ddl(atoms, owner, OWNED_TABLES[owner]), False)
    catalog = reflected(catalog)
    catalog.verify(catalog.basis)
    return catalog


def check(binary, atoms, artifact):
    owners = _generated_case(Path.cwd().resolve(), artifact)
    with TemporaryDirectory(dir="/tmp") as tmp:
        root = Path(tmp).resolve()
        project, private = root / "project", root / "run"
        project.mkdir()
        private.mkdir(mode=0o700)
        database, socket = private / "project.duckdb", private / "db.sock"
        scope = Scope("studio-grants", "c201", str(uuid4()))
        issued = issue_startup_grants(private, database, scope)
        setup, statement, batch = issued.loader.statements
        assert isinstance(setup, BatchAdmissionContext) and isinstance(
            batch, BatchAdmissionContext
        )
        catalogs = {owner: _catalog(atoms, owner) for owner in owners}

        def install(adapter, writer, mode, invocation):
            assert mode == "fresh"
            catalog = catalogs[owners[0]]
            return prepare_owned_schema(
                OwnerSetup(adapter, writer, setup, catalog, catalog.basis),
                invocation,
            )

        admission = LiveProjectAdmission(
            project,
            project,
            database,
            scope,
            binary,
            socket,
            issued.file,
            issued.server_instance,
            issued.runtime_token,
            issued.adapter_bearer,
            issued.create,
            issued.loader.opening,
            statement,
            batch,
            install,
            dict(os.environ),
            catalogs["C211"].basis,
        )
        owner = LiveProjectOwner(admission)
        try:
            owner.process = subprocess.Popen(
                [binary, "--c202", socket, issued.file],
                cwd=private,
                env={
                    **os.environ,
                    "ANECHOIC_C202_RUNTIME_TOKEN": issued.runtime_token,
                },
            )
            owner._await_health()
            owner._adapter(issued.create).provision_database(
                "grant-smoke-create"
            )
            for expected_owner, spec in zip(
                owners, (issued.loader, issued.projection_write, issued.model), strict=True
            ):
                name = spec.opening.original_component
                assert name == expected_owner
                adapter = owner._adapter(spec.opening)
                writer = adapter.open_write(name + "-grant-smoke")
                catalog = catalogs[name]
                grant = spec.statements[0]
                assert isinstance(grant, BatchAdmissionContext)
                receipt = prepare_owned_schema(
                    OwnerSetup(adapter, writer, grant, catalog, catalog.basis),
                    name,
                )
                assert (
                    receipt.owner == name
                    and receipt.writer == writer
                    and receipt.commit_id
                )
            reader = owner._adapter(issued.projection_read.opening)
            handle = reader.open_read("grant-smoke-read")
            result = reader.read_sql(
                handle,
                "grant-smoke-query",
                "SELECT count(*) FROM atom_processor.int_parsed_atoms",
                context=issued.projection_read.statements[0],
            )
            assert result["data"]["rows"] == [[0]], result
        finally:
            owner.stop()
    print(
        "PASS native C202 accepted C201-issued fresh provision, three owner schema writes and C217 RO"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("atoms", type=Path)
    parser.add_argument("generated_cases", type=Path)
    args = parser.parse_args()
    check(
        args.binary.resolve(strict=True),
        args.atoms.resolve(strict=True),
        args.generated_cases.resolve(strict=True),
    )
