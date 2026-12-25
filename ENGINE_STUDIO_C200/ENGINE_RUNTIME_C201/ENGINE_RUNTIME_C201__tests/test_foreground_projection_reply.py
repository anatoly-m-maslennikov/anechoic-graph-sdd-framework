"""Do not reduce a failed compound publication to a successful staging reply."""

from unittest import TestCase
from unittest.mock import patch

from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ProjectionReply,
)

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    CommitReceipt,
    LoadError,
    LoadRequest,
    PipelineReply,
    Scope,
    StagingCommit,
)
from ..foreground_projection import (
    ForegroundProjectionError,
    ForegroundStart,
    ProjectingRuntime,
    foreground_start_failure,
)


class ForegroundReply(TestCase):
    def test_startup_diagnostic_preserves_failed_phase_and_uncertainty(self):
        capture = LoadError("read_source", cause=ValueError("private path"))
        unclear = LoadError(
            "read_source",
            additional_errors=(LoadError("commit_outcome_unknown"),),
        )
        refused = LoadError(
            "required_request_refused",
            cause=ValueError("private database reply"),
        )
        for error, message in (
            (capture, "foreground source capture failed"),
            (unclear, "foreground staging settlement unknown"),
            (refused, "foreground staging did not commit"),
        ):
            step = ForegroundStart(PipelineReply(error=error), None)
            self.assertEqual(
                foreground_start_failure(step, ready=False), message
            )

    def test_convenience_calls_preserve_projection_error_and_settled_stage(
        self,
    ):
        request = LoadRequest(
            "attempt",
            Scope("project", "runtime", "instance"),
            "watcher",
            "g1",
            None,
            "foreground",
            (),
            (),
        )
        receipt = CommitReceipt("c211", "attempt/stage", "commit")
        staged = StagingCommit(request, receipt, (), (receipt,))
        stage = PipelineReply(result=staged, confirmed_effects=(receipt,))
        for method, dispatch, args in (
            ("start", "start_with_projection", ("fresh", "attempt", "g1")),
            ("poll", "poll_with_projection", ("attempt", "g1")),
        ):
            for message, unknown in (
                ("projection refused", False),
                ("projection_outcome_unknown", True),
            ):
                with self.subTest(method=method, unknown=unknown):
                    step = ForegroundStart(
                        stage,
                        ProjectionReply(error=message, is_unknown=unknown),
                    )
                    owner = object.__new__(ProjectingRuntime)
                    with patch.object(
                        owner, dispatch, return_value=step
                    ) as call:
                        with self.assertRaisesRegex(
                            ForegroundProjectionError, message
                        ) as raised:
                            getattr(owner, method)(*args)
                        call.assert_called_once()
                    self.assertIs(
                        raised.exception.step.staging_reply.result, staged
                    )
                    self.assertEqual(raised.exception.is_unknown, unknown)
                    diagnostic = (
                        "settlement unknown" if unknown else "did not commit"
                    )
                    self.assertEqual(
                        foreground_start_failure(step, ready=False),
                        f"foreground projection {diagnostic}",
                    )
