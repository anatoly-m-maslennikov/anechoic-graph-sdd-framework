"""Disposable, issued C202 configuration and C211 catalog fixture for C201."""

import os
import secrets
from uuid import uuid4

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic import Scope
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.tests.c211_process import _ddl
from ..live_project_owner import LiveProjectAdmission
from .native_fixture import contexts, write_grants
from .runtime_staging_process import prepare_source, reader


def fixture_catalog(grants, suffix, calls):
    def catalog(adapter_for, mode):
        calls.append(mode)
        if mode == "fresh":
            installer = adapter_for(grants.installer)
            handle = installer.open_write("installer-" + suffix)
            for number, sql in enumerate(("CREATE SCHEMA anechoic_loader",
                                          *map(_ddl, ("AN-S-5855", "AN-S-5853", "AN-S-5865")))):
                installer.write_sql(handle, f"catalog-{suffix}-{number}", f"catalog-tx-{suffix}-{number}",
                                    sql, context=grants.schema)
        else:
            assert reader(adapter_for, grants)("SELECT count(*) FROM anechoic_loader.stg_atoms") is not None

    return catalog


def selected(binary, root, **options):
    database = options.get("database")
    suffix = options.get("suffix", "a")
    scope = options.get("scope")
    grants = options.get("grants")
    project, atoms, source = prepare_source(root) if not (root / "project").exists() else (
        root / "project", root / "project/_anechoic", next((root / "project/_anechoic").iterdir()))
    if scope is None:
        scope = Scope("runtime-test", "staging-test", str(uuid4()))
    grants = grants or contexts(scope)
    server_instance = str(uuid4())
    database = database or root / "project.duckdb"
    grant_file = root / f"grants-{suffix}.json"
    bearer = secrets.token_urlsafe(32)
    write_grants(grant_file, grants, database, server_instance, bearer)
    calls = []
    admission = LiveProjectAdmission(project, atoms, database, scope, binary, root / f"db-{suffix}.sock",
                                     grant_file, server_instance, secrets.token_urlsafe(32), bearer,
                                     grants.create, grants.writer, grants.statement, grants.batch,
                                     fixture_catalog(grants, suffix, calls), dict(os.environ))
    return admission, grants, calls, source
