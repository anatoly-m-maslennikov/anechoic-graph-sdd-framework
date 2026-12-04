"""Keep Current capture cleanup behind an authoritative outcome."""

import unittest
from unittest.mock import Mock, patch

import httpx2
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as kernel_module,
)


class CurrentCaptureSettlementTests(unittest.TestCase):
    def setUp(self):
        self.http = Mock()
        self.client = kernel_module.KernelClient(
            None, (Mock(), None), self.http, None, Mock(), None, None, Mock()
        )
        self.client._lifecycle_headers = Mock(return_value={})
        self.client._source.stage_graph.return_value = 1
        self.submission = Mock(epoch=3)
        self.submission.model_dump_json.return_value = "{}"

    def publish(self):
        return self.client._publish_capture(
            kernel_module.GRAPH_PUBLICATION_PATH,
            self.submission,
            graph={"operation": "prepare"},
        )

    def test_selected_run_omits_only_the_empty_owner_name(self):
        router = Mock()
        self.client._query_router = router
        self.client._request(
            "run", "SELECT 1", save=False, name=None, preview=None
        )
        router.operation.assert_called_once_with(
            "run", ("SELECT 1",), {"save": False, "preview": None}
        )
        with self.assertRaisesRegex(ValueError, "name is only supported"):
            self.client._request("run", "SELECT 1", save=False, name="saved")
        router.operation.assert_called_once()

    def test_saved_generation_run_executes_once_and_saves_in_python(self):
        router = Mock()
        router.operation.return_value = {"query_id": "result", "rows": [[1]]}
        self.client._query_router = router
        self.client.write_request = Mock(
            side_effect=[
                {"sql": "SELECT 1", "name": "saved"},
                {
                    "saved_query_id": "saved-id",
                    "sql": "SELECT 1",
                    "name": "saved",
                    "kind": "query",
                    "saved_at": "now",
                },
            ]
        )
        result = self.client._request(
            "run", "SELECT 1", save=True, name="saved"
        )
        self.assertEqual(result["saved_query_id"], "saved-id")
        router.operation.assert_called_once_with(
            "run", ("SELECT 1",), {"save": False}
        )
        self.assertEqual(self.client.write_request.call_count, 2)

    def test_saved_generation_transport_loss_is_unknown_and_not_replayed(self):
        router = Mock()
        router.operation.return_value = {"query_id": "result"}
        self.client._query_router = router
        self.client.write_request = Mock(
            side_effect=[
                {"sql": "SELECT 1", "name": None},
                kernel_module.WorkbenchUnavailableError("unknown"),
            ]
        )
        with self.assertRaisesRegex(
            kernel_module.WorkbenchUnavailableError, "unknown"
        ):
            self.client._request("run", "SELECT 1", save=True, name=None)
        router.operation.assert_called_once()
        self.assertEqual(self.client.write_request.call_count, 2)

    def test_saved_generation_rejects_preflight_without_query(self):
        self.client._query_router = Mock()
        self.client.write_request = Mock(
            side_effect=ValueError("invalid name")
        )
        with self.assertRaisesRegex(ValueError, "invalid name"):
            self.client._request("run", "SELECT 1", save=True, name="bad")
        self.client._query_router.operation.assert_not_called()

    def test_saved_generation_rejects_malformed_save_receipt(self):
        self.client._query_router = Mock()
        self.client._query_router.operation.return_value = {
            "query_id": "result"
        }
        self.client.write_request = Mock(
            side_effect=[
                {"sql": "SELECT 1", "name": None},
                {"saved_query_id": "id"},
            ]
        )
        with self.assertRaisesRegex(
            kernel_module.WorkbenchUnavailableError, "outcome is unknown"
        ):
            self.client._request("run", "SELECT 1", save=True)
        self.client._query_router.operation.assert_called_once()
        self.assertEqual(self.client.write_request.call_count, 2)

    def test_failed_generation_activation_degrades_coverage_without_retry(
        self,
    ):
        self.client._query_owner = Mock()
        self.client._query_owner.refresh.side_effect = KeyError("bad receipt")
        with self.assertRaisesRegex(
            kernel_module.WorkbenchUnavailableError,
            "explicit recovery required",
        ):
            self.client._refresh_query_generation()
        self.client._query_owner.refresh.assert_called_once()
        self.assertFalse(self.client.source_coverage_ready)

    def test_workspace_run_pins_new_result_and_releases_prior(self):
        prepared = {
            "arguments": {"workspace_id": "w", "view_id": "v"},
            "view": {"workspace_id": "w", "view_id": "v", "revision": 2},
            "current": {"sql": "SELECT 1"},
            "prior": "old",
            "sql": "SELECT 1",
            "save": False,
            "preview": None,
        }
        self.client._query_owner = Mock()
        self.client._query_router = Mock()
        self.client._query_router.operation.return_value = {
            "query_id": "new",
            "row_count": 1,
            "column_count": 1,
        }
        self.client.write_request = Mock(
            side_effect=[
                prepared,
                {"workspace_id": "w", "view_id": "v", "query_id": "new"},
            ]
        )
        result = self.client._generation_workspace(
            "view_run", {"workspace_id": "w", "view_id": "v"}
        )
        self.assertEqual(result["query_id"], "new")
        self.assertEqual(
            self.client._query_owner.result_control.call_args_list,
            [
                unittest.mock.call("old", "drop"),
                unittest.mock.call("new", "pin"),
            ],
        )
        self.client._query_router.operation.assert_called_once()

    def test_workspace_run_does_not_discard_result_after_unknown_install(self):
        prepared = {
            "arguments": {"workspace_id": "w", "view_id": "v"},
            "view": {"workspace_id": "w", "view_id": "v", "revision": 2},
            "current": {"sql": "SELECT 1"},
            "prior": None,
            "sql": "SELECT 1",
            "save": False,
            "preview": None,
        }
        self.client._query_owner = Mock()
        self.client._query_router = Mock()
        self.client._query_router.operation.return_value = {
            "query_id": "new",
            "row_count": 1,
            "column_count": 1,
        }
        self.client.write_request = Mock(
            side_effect=[
                prepared,
                kernel_module.WorkbenchUnavailableError("unknown"),
            ]
        )
        with self.assertRaises(kernel_module.WorkbenchUnavailableError):
            self.client._generation_workspace(
                "view_run", {"workspace_id": "w", "view_id": "v"}
            )
        self.client._query_owner.result_control.assert_called_once_with(
            "new", "pin"
        )

    def test_pre_dispatch_failure_cleans_its_stage(self):
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaisesRegex(ValueError, "local refusal"):
                with self.client._staged_capture(self.submission):
                    raise ValueError("local refusal")
        discard.assert_called_once()
        self.http.request.assert_not_called()

    def test_local_manifest_change_cleans_its_stage(self):
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaises(kernel_module.NativeManifestChanged):
                with self.client._staged_capture(self.submission):
                    raise kernel_module.NativeManifestChanged("changed")
        discard.assert_called_once()
        self.http.request.assert_not_called()

    def test_exact_stale_refusal_cleans_and_does_not_redispatch(self):
        self.http.request.return_value = httpx2.Response(
            409,
            json={
                "error": {"code": "stale_projection_basis", "message": "stale"}
            },
        )
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaises(kernel_module.StaleProjectionBasis):
                self.publish()
        discard.assert_called_once()
        self.assertEqual(self.http.request.call_count, 1)

    def test_formal_stale_refusal_cleans_its_stage(self):
        self.http.request.return_value = httpx2.Response(
            409,
            json={
                "error": {"code": "stale_projection_basis", "message": "stale"}
            },
        )
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaises(kernel_module.StaleProjectionBasis):
                with self.client._staged_capture(self.submission) as stage:
                    self.client._send_capture(
                        kernel_module.FORMAL_PUBLICATION_PATH, stage
                    )
        discard.assert_called_once()
        self.assertEqual(self.http.request.call_count, 1)

    def test_transport_loss_keeps_the_upload_and_does_not_redispatch(self):
        self.http.request.side_effect = httpx2.ConnectError("lost")
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaisesRegex(
                kernel_module.WorkbenchUnavailableError, "outcome is unknown"
            ):
                self.publish()
        discard.assert_not_called()
        self.assertEqual(self.http.request.call_count, 1)

    def test_contradictory_refusal_keeps_the_upload(self):
        self.http.request.return_value = httpx2.Response(
            200,
            json={
                "error": {"code": "stale_projection_basis", "message": "stale"}
            },
        )
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaisesRegex(
                kernel_module.WorkbenchUnavailableError, "outcome is unknown"
            ):
                self.publish()
        discard.assert_not_called()
        self.assertEqual(self.http.request.call_count, 1)

    def test_confirmed_success_cleans_its_stage(self):
        self.http.request.return_value = httpx2.Response(
            200, json={"result": {"accepted": True, "epoch": 4}}
        )
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            self.assertEqual(self.publish(), {"accepted": True, "epoch": 4})
        discard.assert_called_once()
        self.assertEqual(self.http.request.call_count, 1)

    def test_watcher_stale_refusal_clears_pending_and_stage(self):
        self.submission.watcher_receipt = Mock()
        self.submission.model_pin = ("model", "revision", "digest")
        self.submission.operation = "capture_delta"
        self.submission.paths = ["source.md"]
        self.http.request.return_value = httpx2.Response(
            409,
            json={
                "error": {"code": "stale_projection_basis", "message": "stale"}
            },
        )
        with (
            patch.object(kernel_module, "CurrentWatcherAtomAttempt"),
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaises(kernel_module.StaleProjectionBasis):
                self.client._publish_current_watcher_atom(
                    self.submission, Mock()
                )
        self.assertIsNone(self.client._watcher_atom_attempt)
        discard.assert_called_once()
        self.assertEqual(self.http.request.call_count, 1)

    def test_watcher_unknown_keeps_pending_when_proof_is_unavailable(self):
        self.submission.watcher_receipt = Mock()
        self.submission.model_pin = ("model", "revision", "digest")
        self.submission.operation = "capture_delta"
        self.submission.paths = ["source.md"]
        self.http.request.side_effect = httpx2.ConnectError("lost")
        with (
            patch.object(
                kernel_module, "CurrentWatcherAtomAttempt"
            ) as attempt,
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
            patch.object(
                self.client,
                "_recover_current_watcher_atom",
                side_effect=kernel_module.WorkbenchUnavailableError(
                    "no proof"
                ),
            ) as proof,
        ):
            with self.assertRaises(kernel_module.WorkbenchUnavailableError):
                self.client._publish_current_watcher_atom(
                    self.submission, Mock()
                )
        self.assertIs(self.client._watcher_atom_attempt, attempt.return_value)
        proof.assert_called_once()
        discard.assert_not_called()
        self.assertEqual(self.http.request.call_count, 1)

    def test_malformed_success_keeps_the_upload(self):
        self.http.request.return_value = httpx2.Response(
            200, json={"result": {"accepted": True, "epoch": 99}}
        )
        with (
            patch.object(kernel_module, "seal_capture"),
            patch.object(kernel_module, "discard_capture") as discard,
        ):
            with self.assertRaisesRegex(
                kernel_module.WorkbenchUnavailableError, "outcome is unknown"
            ):
                self.publish()
        discard.assert_not_called()
        self.assertEqual(self.http.request.call_count, 1)
