"""A refresh refusal stops the Canon chain after the confirmed Model write."""

from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
    Connection,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ProjectionBinding,
    ProjectionCommit,
    ProjectionJob,
    ProjectionReply,
)

from ...PROCESSORS_C204.PROJECT_MODEL_C213.regular_model import ModelCommit
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    CommitReceipt,
    LoadRequest,
    Scope,
    StagingCommit,
)
from .. import canon_rebuild


def projection_fixture():
    scope = Scope("project", "studio", "instance")
    request = LoadRequest(
        "load", scope, "watcher", "g1", None, "foreground", (), ()
    )
    started = CommitReceipt("c211", "load/start", "s0")
    settled = CommitReceipt("c211", "load/stage", "s1")
    staged = StagingCommit(request, settled, (), (started, settled))
    owner = object()

    def connection(component, key, mode):
        return Connection(
            "open",
            "db",
            "storage",
            scope.project,
            scope.runtime,
            scope.instance_id,
            key,
            mode,
            component,
            owner,
        )

    authority = (
        scope.project,
        scope.runtime,
        scope.instance_id,
        "db",
        "storage",
        "db",
    )
    binding = ProjectionBinding(
        Path("/project/db"),
        Mock(spec=C209Adapter),
        connection("C211", "c211", "RW"),
        staged,
        Mock(spec=C209Adapter),
        connection("C217", "reader", "RO"),
        Mock(spec=C209Adapter),
        connection("C217", "c217", "RW"),
        AdmissionContext(
            *authority, "read_sql", "read", original_component="C217"
        ),
        BatchAdmissionContext(
            *authority,
            "publishAtomsAndRelations",
            "write",
            original_component="C217",
        ),
        "C00",
    )
    return staged, binding


class CanonHandoff(TestCase):
    def test_unsettled_refresh_is_not_retried_or_used_by_downstream_builders(
        self,
    ):
        staged, binding = projection_fixture()
        job = ProjectionJob("initial", "project", "image", "canonical")
        prior = ProjectionCommit(
            job,
            staged,
            "initial/atoms",
            CommitReceipt("c217", "initial/projection", "p1"),
        )
        model = ModelCommit(
            "extended",
            "canonical",
            "cycle/model",
            binding.writer,
            "server",
            "m1",
        )
        for unknown in (False, True):
            with (
                self.subTest(unknown=unknown),
                patch.object(ProjectionBinding, "verify"),
                patch.object(
                    canon_rebuild, "publish_model", return_value=model
                ) as build,
                patch.object(
                    canon_rebuild,
                    "publish_atoms_and_relations",
                    return_value=ProjectionReply(
                        error="refresh failed", is_unknown=unknown
                    ),
                ) as refresh,
                patch.object(canon_rebuild, "publish_structure") as structure,
                patch.object(canon_rebuild, "publish_formal_spec") as formal,
            ):
                with self.assertRaisesRegex(
                    canon_rebuild.CanonRefreshError, "refresh failed"
                ) as caught:
                    canon_rebuild.rebuild_canon(
                        Mock(),
                        binding,
                        prior,
                        "cycle",
                        Path("/blueprint"),
                        Mock(),
                        Mock(),
                    )
                build.assert_called_once()
                refresh.assert_called_once()
                self.assertIs(caught.exception.model, model)
                self.assertEqual(caught.exception.is_unknown, unknown)
                structure.assert_not_called()
                formal.assert_not_called()
