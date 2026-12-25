"""Disposable, issued C202 configuration and C211 catalog fixture for C201."""

import os
import secrets
from uuid import uuid4

from ...LIBRARIES.schema_setup.schema_setup__shared import (
    OwnerSetup,
    prepare_owned_schema,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)
from ..live_project_owner import LiveProjectAdmission
from .native_fixture import contexts, owned_loader_catalog, write_grants
from .runtime_staging_process import prepare_source


def fixture_catalog(grants, definitions, calls):
    def catalog(adapter, writer, mode, invocation):
        calls.append(mode)
        setup = OwnerSetup(
            adapter,
            writer,
            grants.loader_setup,
            definitions,
            definitions.basis,
        )
        return prepare_owned_schema(setup, invocation)

    return catalog


def selected(binary, root, **options):
    database = options.get("database")
    suffix = options.get("suffix", "a")
    scope = options.get("scope")
    grants = options.get("grants")
    project, atoms, source = (
        prepare_source(root)
        if not (root / "project").exists()
        else (
            root / "project",
            root / "project/_anechoic",
            next((root / "project/_anechoic").iterdir()),
        )
    )
    if scope is None:
        scope = Scope("runtime-test", "staging-test", str(uuid4()))
    grants = grants or contexts(scope)
    server_instance = str(uuid4())
    database = database or root / "project.duckdb"
    grant_file = root / f"grants-{suffix}.json"
    bearer = secrets.token_urlsafe(32)
    write_grants(grant_file, grants, database, server_instance, bearer)
    calls = []
    definitions = owned_loader_catalog()
    admission = LiveProjectAdmission(
        project,
        atoms,
        database,
        scope,
        binary,
        root / f"db-{suffix}.sock",
        grant_file,
        server_instance,
        secrets.token_urlsafe(32),
        bearer,
        grants.create,
        grants.writer,
        grants.statement,
        grants.batch,
        fixture_catalog(grants, definitions, calls),
        dict(os.environ),
        definitions.basis,
    )
    return admission, grants, calls, source
