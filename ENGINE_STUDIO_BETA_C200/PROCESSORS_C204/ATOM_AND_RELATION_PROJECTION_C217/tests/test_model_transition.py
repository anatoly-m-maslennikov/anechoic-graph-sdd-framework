"""Receipt-level controls for switching the retained C217 publication basis."""

from dataclasses import replace
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import (
    Connection,
)

from ....SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    CommitReceipt,
    LoadRequest,
    Scope,
    StagingCommit,
)
from ...PROJECT_MODEL_C213.committed_basis import verify_committed_basis
from ...PROJECT_MODEL_C213.regular_model import ModelCommit
from .. import publish_atoms_and_relations as endpoint
from ..publish_atoms_and_relations import (
    ProjectionBinding,
    ProjectionCommit,
    ProjectionJob,
    verify_generation,
)
from ..publish_atoms_and_relations._compiler import VerifiedImage


class TransitionAdmission(TestCase):
    def setUp(self):
        self.writer = Connection(
            "open", "db", "disk", "p", "r", "i", "c217", "RW", "C217", object()
        )
        writer = replace(
            self.writer, original_component="C213", connection_id="c213"
        )
        self.model = ModelCommit(
            "extended",
            "canonical",
            "build/model",
            writer,
            "server",
            "model-commit",
        )
        load = LoadRequest(
            "load",
            Scope("p", "r", "i"),
            "watcher",
            "g1",
            None,
            "foreground",
            (),
            (),
        )
        stage_commit = CommitReceipt("c211", "load/stage", "stage-commit")
        self.staged = StagingCommit(load, stage_commit, (), (stage_commit,))
        first = ProjectionJob(
            "first", "project-manifest", "image", "canonical"
        )
        commit = CommitReceipt("c217", "first/projection", "projection-commit")
        self.prior = ProjectionCommit(
            first, self.staged, "first/atoms", commit
        )
        self.binding = SimpleNamespace(
            prior_publication=self.prior,
            canon_model_commit=self.model,
            writer=self.writer,
            writer_adapter=SimpleNamespace(_server_instance="server"),
        )
        self.refresh = replace(first, job_id="refresh", model_basis="extended")

    def test_changed_model_requires_the_exact_retained_generation(self):
        verify_generation(self.binding, self.refresh, self.staged)
        successor = replace(
            self.staged,
            request=replace(
                self.staged.request,
                generation="g2",
                previous_generation="g1",
                phase="continuous",
            ),
        )
        with self.assertRaises(ValueError):
            verify_generation(self.binding, self.refresh, successor)
        self.binding.canon_model_commit = None
        with self.assertRaises(ValueError):
            verify_generation(self.binding, self.refresh, successor)
        verify_generation(
            self.binding,
            replace(self.refresh, model_basis="canonical"),
            successor,
        )

    def test_reject_foreign_or_unsettled_model_commits(self):
        for altered in (
            replace(self.model, previous_basis="other"),
            replace(self.model, basis="other"),
            replace(self.model, commit_id=""),
            replace(self.model, server_instance="other"),
            replace(self.model, writer=self.writer),
            replace(self.model, transaction="foreign"),
        ):
            with self.subTest(altered=altered), self.assertRaises(ValueError):
                self.binding.canon_model_commit = altered
                verify_generation(self.binding, self.refresh, self.staged)

    def test_changed_validator_receipt_blocks_native_write_dispatch(self):
        binding = Mock(spec=ProjectionBinding, **vars(self.binding))
        binding.writer_adapter = Mock(_server_instance="server")
        pin = VerifiedImage("extended", {"templates": []}, "receipt-1")
        binding.canon_model_commit = replace(
            self.model, package_receipt=pin.package_receipt
        )
        image = Mock()
        image.verify.side_effect = [
            pin,
            replace(pin, package_receipt="receipt-2"),
        ]
        with (
            patch.object(endpoint, "read_snapshot"),
            patch.object(endpoint, "_compile_args"),
            patch.object(endpoint, "compile_publication", return_value={}),
        ):
            reply = endpoint.publish_atoms_and_relations(
                binding, self.refresh, self.staged, image
            )
        self.assertEqual(
            reply.error,
            "Paired C213 Model or validator changed before dispatch",
        )
        self.assertFalse(reply.is_unknown)
        binding.writer_adapter.write_sql.assert_not_called()

    def test_validator_must_match_the_complete_committed_template_catalog(
        self,
    ):
        canonical = {"id": "decision"}
        project = {"id": "project_axiom"}
        document = {"templates": [canonical, project]}
        models = [{"basis": "extended", "model": document}]
        templates = [
            {"basis": "extended", "id": entry["id"], "template": entry}
            for entry in document["templates"]
        ]
        verify_committed_basis("extended", document, models, templates)
        for catalog in (
            templates[:1],
            [templates[0], templates[0]],
            [*templates, templates[0]],
            [templates[0], {**templates[1], "basis": "canonical"}],
        ):
            with self.subTest(catalog=catalog), self.assertRaises(ValueError):
                verify_committed_basis("extended", document, models, catalog)
