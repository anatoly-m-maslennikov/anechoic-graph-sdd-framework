"""A refresh refusal stops the Canon chain after the confirmed Model write."""

from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from ...PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations import (
    ProjectionBinding,
    ProjectionCommit,
    ProjectionJob,
    ProjectionReply,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    CommitReceipt,
)
from .. import canon_rebuild


class CanonHandoff(TestCase):
    def test_unsettled_refresh_is_not_retried_or_used_by_downstream_builders(
        self,
    ):
        staged = Mock()
        writer = Mock(connection_id="c217")
        binding = ProjectionBinding(
            Path("/project/db"),
            Mock(),
            Mock(),
            staged,
            Mock(),
            Mock(),
            Mock(),
            writer,
            Mock(),
            Mock(),
            "C00",
        )
        job = ProjectionJob("initial", "project", "image", "canonical")
        prior = ProjectionCommit(
            job,
            staged,
            "initial/atoms",
            CommitReceipt("c217", "initial/projection", "p1"),
        )
        model = Mock(basis="extended")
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
