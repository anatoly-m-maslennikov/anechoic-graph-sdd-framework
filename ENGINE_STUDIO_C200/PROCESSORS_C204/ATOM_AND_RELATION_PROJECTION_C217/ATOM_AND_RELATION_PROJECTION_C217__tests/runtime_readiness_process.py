"""Real C201 startup and readiness through C211/C217 and native C202."""

import argparse
import os
import secrets
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from bootstrap_validation_process import populate

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201 import foreground_projection
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.native_fixture import (
    drop_relay,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.runtime_staging_process import (
    ObservedWatcher,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.foreground_projection import (
    ProjectingRuntime,
    ProjectionStartup,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.live_project_owner import (
    LiveProjectAdmission,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    C209Adapter,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.declarations import (
    owner_catalog,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.schema_setup__shared import (
    OwnerSetup,
    prepare_owned_schema,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    SPEC,
    contexts,
    install_model,
    install_owner,
    write_grants,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
    ProjectionJob,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)


def setup(
    binary,
    root,
    image,
    disposition,
    root_carrier=None,
    project_carriers=(),
    *,
    extra_grants=None,
    project_id="c201-native",
    prepared_project=None,
):
    if prepared_project is None:
        project, control, declaration = prepare_carriers(
            root, root_carrier, project_carriers
        )
    else:
        project, control, declaration = prepared_project
    scope = Scope(project_id, "readiness", str(uuid4()))
    grants = contexts(scope)
    db_path, socket, grants_path = (
        root / "project.duckdb",
        root / "db.sock",
        root / "grants.json",
    )
    server_instance, bearer = str(uuid4()), secrets.token_urlsafe(32)
    extra = () if extra_grants is None else extra_grants(scope)
    write_grants(
        grants_path, grants, db_path, server_instance, bearer, extra=extra
    )
    definitions = owner_catalog(SPEC.parent, "C211")
    relay_path = root / "relay.sock" if disposition == "lost" else None
    job = ProjectionJob(
        "foreground",
        "admitted-manifest",
        "image-1",
        "foreign-basis" if disposition == "refused" else image.verify().basis,
    )

    def catalog(loader, writer, mode, invocation):
        assert mode == "fresh"
        result = prepare_owned_schema(
            OwnerSetup(
                loader,
                writer,
                grants.loader_setup,
                definitions,
                definitions.basis,
            ),
            invocation,
        )
        install_owner(
            owner._adapter, grants.projection_rw, grants.projection_setup
        )
        install_model(owner._adapter, grants, image.model)
        return result

    class RelayedRuntime(ProjectingRuntime):
        def _adapter(self, context):
            adapter = super()._adapter(context)
            if (
                relay_path is None
                or context != grants.projection_rw
                or not getattr(self, "projecting", False)
            ):
                return adapter
            credential = SimpleNamespace(
                **{**vars(adapter._credential), "socket_path": relay_path}
            )
            return C209Adapter(
                relay_path,
                context,
                credential=credential,
                server_instance=server_instance,
            )

        def _publish_foreground(self):
            self.projecting = True
            return super()._publish_foreground()

    admission = LiveProjectAdmission(
        project,
        control,
        db_path,
        scope,
        binary,
        socket,
        grants_path,
        server_instance,
        secrets.token_urlsafe(32),
        bearer,
        grants.create,
        grants.writer,
        grants.statement,
        grants.batch,
        catalog,
        dict(os.environ),
        definitions.basis,
        project_declaration=declaration,
    )
    projection = ProjectionStartup(
        job,
        image,
        grants.projection_ro,
        grants.projection_rw,
        grants.projection_read,
        grants.projection_batch,
        "C1",
    )

    def test_watcher(project, control, *, watch_root_files=False):
        watcher = ObservedWatcher(project, control)
        watcher._watch_root_files = watch_root_files
        return watcher

    owner = RelayedRuntime(admission, projection, watcher_factory=test_watcher)
    return owner, grants, relay_path


def prepare_carriers(root, root_carrier, project_carriers):
    project = root / "project"
    control = project / "atoms"
    control.mkdir(parents=True)
    if project_carriers:
        for carrier in project_carriers:
            (control / carrier.name).write_bytes(carrier.read_bytes())
    else:
        populate(control)
    declaration = None
    if root_carrier is not None:
        declaration = project / root_carrier.name
        declaration.write_bytes(root_carrier.read_bytes())
    return project, control, declaration


def read_projection(owner, grants):
    adapter = owner._adapter(grants.projection_ro)
    reader = adapter.open_read("check-ready")
    return adapter.read_sql(
        reader,
        "read-visible",
        "SELECT count(*) FROM atom_processor.mrt_atoms",
        context=grants.projection_read,
    )["data"]["rows"]


def check_project_row(owner, grants):
    adapter = owner._adapter(grants.projection_ro)
    handle = adapter.open_read("check-project-row")
    rows = adapter.read_sql(
        handle,
        "project-from-mrt",
        'SELECT "Header.Directive.Template", '
        'CAST("Header.Directive.Specification.Tier" AS VARCHAR), "Content.Formal Identity" '
        'FROM atom_processor.mrt_atoms WHERE "Header.Identity.ID" = ?',
        ["AN-S-3037"],
        context=grants.projection_read,
    )["data"]["rows"]
    assert len(rows) == 1 and rows[0][:2] == ["project_declaration", "-1"], (
        rows
    )
    assert (
        '"id": "C00"' in rows[0][2] and "projectStartupSettings" in rows[0][2]
    ), rows


def wrong_commit(*args):
    reply = publish_live(*args)
    assert reply.result is not None, reply
    foreign = replace(
        reply.result.database_commit, connection_id="different-issued-handle"
    )
    return replace(
        reply, result=replace(reply.result, database_commit=foreign)
    )


publish_live = foreground_projection.publish_atoms_and_relations


def assert_refusal(owner, grants, reply, relay):
    assert owner.readiness is None and reply.result is None
    if relay is not None:
        assert (
            reply.is_unknown
            and owner.uncertain
            and owner.reserved_projection is not None
        )
        assert relay.settled and relay.forwards == 1 and not relay.failures
        assert (
            read_projection(owner, grants) == [[2]] and owner.readiness is None
        )
    elif reply.error == "uncorrelated_projection":
        assert (
            reply.is_unknown
            and owner.uncertain
            and owner.reserved_projection is not None
        )
        assert (
            read_projection(owner, grants) == [[2]] and owner.readiness is None
        )
    else:
        assert (
            not reply.is_unknown
            and "verified image" in reply.error
            and owner.reserved_projection is None
        )
    try:
        owner.poll("no-dispatch", "g2")
    except RuntimeError as error:
        assert "did not settle as Ready" in str(error)
    else:
        raise AssertionError("Not-Ready Runtime dispatched a later batch")


def run_case(binary, image, disposition, root_carrier=None):
    with TemporaryDirectory(prefix="c201-ready-", dir="/tmp") as location:
        root = Path(location).resolve()
        owner, grants, path = setup(
            binary, root, image, disposition, root_carrier
        )
        relay = (
            drop_relay(
                path, owner.admission.socket_path, "foreground/projection"
            )
            if path
            else nullcontext(None)
        )
        alteration = (
            patch.object(
                foreground_projection,
                "publish_atoms_and_relations",
                wrong_commit,
            )
            if disposition == "wrong_commit"
            else nullcontext()
        )
        with relay as response_drop, alteration:
            assert owner.readiness is None
            try:
                startup = owner.start_with_projection("fresh", "initial", "g1")
                assert (
                    startup.staging_reply.result is not None
                    and startup.projection_reply is not None
                )
                reply = startup.projection_reply
                if disposition == "ready":
                    assert (
                        reply.result
                        and owner.readiness == reply.result
                        and owner.reserved_projection is None
                    )
                    assert reply.result.staged == startup.staging_reply.result
                    assert (
                        reply.result.database_commit.transaction_id
                        == "foreground/projection"
                    )
                    assert read_projection(owner, grants) == [
                        [2 if root_carrier is None else 3]
                    ]
                    if root_carrier is not None:
                        check_project_row(owner, grants)
                        assert any(
                            change.path
                            == str(owner.admission.project_declaration)
                            for change in reply.result.staged.request.changes
                        )
                else:
                    assert_refusal(owner, grants, reply, response_drop)
            finally:
                owner.stop()
            assert (
                owner.readiness is None
                and owner.process is not None
                and owner.process.poll() is not None
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in (
        "binary",
        "model",
        "package",
        "lean",
        "formal_package",
        "rule_package",
    ):
        parser.add_argument(field, type=Path)
    parser.add_argument("--project-declaration", type=Path)
    args = parser.parse_args()
    if (Path(__file__).resolve().parents[4] / ".git").exists():
        parser.error("Run only from an isolated Git archive")
    image = ImageBasis(
        *(
            getattr(args, field).resolve(strict=True)
            for field in (
                "model",
                "package",
                "lean",
                "formal_package",
                "rule_package",
            )
        )
    )
    binary = args.binary.resolve(strict=True)
    for disposition in ("ready", "refused", "wrong_commit", "lost"):
        run_case(binary, image, disposition)
        print(f"PASS C201 native foreground {disposition}", flush=True)
    if args.project_declaration:
        run_case(
            binary,
            image,
            "ready",
            args.project_declaration.resolve(strict=True),
        )
        print(
            "PASS staged Project Declaration committed to native mrt_atoms",
            flush=True,
        )


if __name__ == "__main__":
    main()
