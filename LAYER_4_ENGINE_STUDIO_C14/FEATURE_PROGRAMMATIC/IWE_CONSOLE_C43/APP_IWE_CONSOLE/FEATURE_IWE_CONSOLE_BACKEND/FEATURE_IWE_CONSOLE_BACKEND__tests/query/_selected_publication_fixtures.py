"""Exercise selected Workbench publication through the owned fixtures."""

import asyncio
from contextlib import asynccontextmanager, suppress
from hashlib import sha256
import os
from pathlib import Path
import socket
import sys
import httpx2
import pytest
from pydantic import BaseModel
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    open_read,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared import (
    resolve_native_project,
)


class _LifecycleReference(BaseModel):
    atom_id: str
    version: int | None = None
    draft: bool = False


class _FixtureManifestIdentity(BaseModel):
    name: str
    prefix: str


def _validate_fixture_manifest(fields, component_id):
    assert component_id == "C00"
    assert fields["name"] == "Example" and fields["prefix"] == "AN"
    return _FixtureManifestIdentity(
        name=fields["name"], prefix=fields["prefix"]
    )


class _ProjectArgs(BaseModel):
    project_root: str
    control_root: str
    instance_id: str
    host_project_root: str | None
    manifest_sha256: str
    default_workbench_storage: str
    default_journal_storage: str


@pytest.fixture
def sealed(monkeypatch):
    paths = [
        os.environ.get(name)
        for name in (
            "C115_TYPED_SPECIMEN",
            "ANECHOIC_C115_BINARY",
            "ANECHOIC_ATOM_WATCHER",
            "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
        )
    ]
    if not all(paths):
        pytest.skip(
            "Supply the sealed C115 specimen, binary, watcher and DuckPGQ"
        )
    specimen, binary, _, _ = map(Path, paths)
    assert sha256(binary.read_bytes()).hexdigest() == (
        "2d380e2540f16dfb7f00ab3cd00c2bff1ac6c308ad68daa41a241a1646ae832a"
    )
    ledger = (specimen / "sha256.txt").read_bytes()
    assert sha256(ledger).hexdigest() == (
        "73881699ef69d9a7a3862dd34a0ea3ec694aaca8528b46b007b22f0610611e2f"
    )
    for line in ledger.decode().splitlines():
        digest, name = line.split(maxsplit=1)
        assert sha256((specimen / name).read_bytes()).hexdigest() == digest
    monkeypatch.setenv("ANECHOIC_ATOM_INGEST", "python")
    return specimen


def _fixture_selection(root, control, *, validator=None):
    return resolve_native_project(
        root,
        control,
        validate_manifest=validator or _validate_fixture_manifest,
    )


def _project(root, sealed):
    control = root / "_anechoic_example"
    control.mkdir(parents=True)
    manifest = control / "AN-S-1-PROJECT_MANIFEST--manifest.md"
    manifest.write_bytes((sealed / "manifest.md").read_bytes())
    archive = control / "09_archived" / "AN-S-3@1-archived--record.md"
    archive.parent.mkdir()
    archive.write_bytes((sealed / "archived.md").read_bytes())
    selection = resolve_native_project(
        root, control.name, validate_manifest=_validate_fixture_manifest
    )
    return control, _ProjectArgs(
        project_root=str(root),
        control_root=control.name,
        instance_id=selection.instance_id,
        host_project_root=None,
        manifest_sha256=selection.manifest_sha256,
        default_workbench_storage="memory",
        default_journal_storage="files",
    )


def _carrier(control, number, *, bad_timestamp=False):
    filename = f"AN-S-{number}-DES-SOLUTION--link.md"
    path = control / filename
    stamp = "2026-11-19T00:00:00Z"
    stamp = stamp if bad_timestamp else repr(stamp)
    path.write_text(
        f"""---
atom_family: SPEC
atom_id: AN-S-{number}
container: {{component: C00}}
tier: 2
context: {{template: solution, viewpoint: DES}}
state: {{status: active, version: 1, updated_at: {stamp}}}
relations: {{REFERENCES: [AN-S-1]}}
---

## Summary

Link
""",
        encoding="utf-8",
    )
    return path


def _catalog_reader(owner):
    return open_read(
        owner.database_socket,
        owner.selection.instance_id,
        credential=owner.lifecycle_catalog_grant,
    )


def _lookup(reader, generation, number, *, version=None):
    return reader.lifecycle_atom_path(
        generation,
        _LifecycleReference(atom_id=f"AN-S-{number}", version=version),
    )


def _creation(root, path):
    return {
        "operation": "create",
        "old_path": None,
        "new_path": path.relative_to(root).as_posix(),
    }


@asynccontextmanager
async def _public_workbench(args):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    launcher = await asyncio.create_subprocess_exec(
        sys.executable,
        "-B",
        "-P",
        "-m",
        "FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime",
        "--project-root",
        args.project_root,
        "--control-root",
        args.control_root,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    )
    try:
        async with httpx2.AsyncClient(
            base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=None
        ) as client:
            while launcher.returncode is None:
                try:
                    health = await client.get("/anechoic/health")
                except httpx2.ConnectError:
                    pass
                else:
                    if (
                        health.status_code == 200
                        and health.json().get("state") == "ready"
                    ):
                        break
                await asyncio.sleep(0.05)
            else:
                raise RuntimeError(
                    f"C117 exited during startup: {launcher.returncode}"
                )
            yield client
    finally:
        if launcher.returncode is None:
            with suppress(ProcessLookupError):
                launcher.terminate()
        await launcher.wait()


_SQL = "SELECT reference FROM atoms WHERE status_group = 'Current' ORDER BY reference"


_INLINE = {"result_delivery": "inline"}


def _configure_graph(control, args, config):
    path = next(control.glob("*PROJECT_MANIFEST*.md"))
    original = path.read_text(encoding="utf-8")
    parameters = {"runtime": {"workbench": {"import_graph": config}}}
    updated = original.replace(
        "prefix='AN'))", f"prefix='AN', parameters={parameters!r}))"
    )
    assert updated != original
    path.write_text(updated, encoding="utf-8")
    args.manifest_sha256 = sha256(path.read_bytes()).hexdigest()
