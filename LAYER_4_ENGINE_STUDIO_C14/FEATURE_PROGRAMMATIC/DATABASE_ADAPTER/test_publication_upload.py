"""Verify one-dispatch publication and sealed stream integrity."""

from hashlib import sha256
import unittest
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._write import (
    KernelWriteError,
    PublicationUpload,
    WriteProtocol,
)


class PublicationUploadTests(unittest.TestCase):
    def test_seals_the_concatenated_stream(self):
        generation = "test"
        writer = Mock(instance_id="project")
        writer._write.side_effect = [
            {"status": "staged", "generation": generation},
            {"status": "staged", "generation": generation},
            {"status": "sealed", "generation": generation},
        ]
        upload = PublicationUpload(writer, "/rebuild", generation)
        graph = b"a" * 65535 + b"\n"
        atom = b"null\n"
        upload.append(iter([graph[:-1]]))
        upload.append(iter([graph[-1:], atom]))
        upload.seal({"basis": {}}, fact_prefix=True)
        calls = writer._write.call_args_list
        self.assertEqual(calls[0].args[0]["payload"], list(graph))
        self.assertEqual(calls[1].args[0]["payload"], list(atom))
        self.assertEqual(
            calls[2].args[0],
            {
                "instance_id": "project",
                "generation": generation,
                "submission": {"basis": {}},
                "fact_prefix": True,
                "part_count": 2,
                "byte_count": len(graph) + len(atom),
                "stream_sha256": sha256(graph + atom).hexdigest(),
            },
        )

    def test_failed_upload_never_dispatches_again(self):
        for unknown in (False, True):
            with self.subTest(unknown=unknown):
                writer = Mock(instance_id="project")
                writer._write.side_effect = KernelWriteError(
                    "failed", outcome_unknown=unknown
                )
                upload = PublicationUpload(writer, "/rebuild", "one")
                with self.assertRaises(KernelWriteError):
                    upload.append([b"a" * 65536])
                for action in (
                    lambda: upload.append([b"x" * 65536]),
                    lambda: upload.seal({}),
                    upload.commit,
                    upload.discard,
                ):
                    with self.assertRaises(KernelWriteError):
                        action()
                self.assertEqual(writer._write.call_count, 1)
                self.assertEqual(upload.outcome_unknown, unknown)
                writer._write.side_effect = None
                writer._write.return_value = {
                    "generation": "two",
                    "status": "sealed",
                }
                PublicationUpload(writer, "/rebuild", "two").seal({})
                self.assertEqual(writer._write.call_count, 2)

    def test_malformed_commit_receipt_fences_all_actions(self):
        writer = Mock(instance_id="project")
        writer._write.return_value = {"status": "ready", "target": "all"}
        upload = PublicationUpload(writer, "/rebuild", "one")
        with self.assertRaises(KernelWriteError):
            upload.commit(rebuild_target="all")
        self.assertTrue(upload.outcome_unknown)
        for action in (
            lambda: upload.append([b"x" * 65536]),
            lambda: upload.seal({}),
            upload.commit,
            upload.discard,
        ):
            with self.assertRaises(KernelWriteError):
                action()
        self.assertEqual(writer._write.call_count, 1)

    def test_response_contract_and_commit_ambiguity(self):
        writer = WriteProtocol("socket", "project", headers={})
        cases = [
            (
                400,
                b'{"error":{"code":"value_error","message":"refused"}}',
                "stage",
                False,
            ),
            (
                200,
                b'{"error":{"code":"value_error","message":"refused"}}',
                "stage",
                True,
            ),
            (400, b'{"error":{"code":"value_error"}}', "stage", True),
            (
                500,
                b'{"error":{"code":"value_error","message":"failed"}}',
                "stage",
                True,
            ),
            (
                400,
                b'{"error":{"code":"value_error","message":"failed"}}',
                "commit",
                True,
            ),
            (
                409,
                b'{"error":{"code":"publication_state_conflict","message":"conflict"}}',
                "stage",
                True,
            ),
        ]
        for status, body, action, unknown in cases:
            with self.subTest(status=status, action=action, body=body):
                with patch(
                    "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._transport.post_json",
                    return_value=(status, body),
                ):
                    with self.assertRaises(KernelWriteError) as caught:
                        writer._write({}, path="/rebuild/" + action)
                self.assertEqual(caught.exception.outcome_unknown, unknown)

    def test_empty_rebuild_seals_without_staging(self):
        writer = Mock(instance_id="project")
        writer._write.return_value = {"status": "sealed", "generation": "test"}
        upload = PublicationUpload(writer, "/rebuild", "test")
        upload.seal({"basis": {}})
        body = writer._write.call_args.args[0]
        self.assertEqual(writer._write.call_count, 1)
        self.assertEqual(body["part_count"], 0)
        self.assertEqual(body["byte_count"], 0)
        self.assertEqual(body["stream_sha256"], sha256(b"").hexdigest())
