"""Verify byte-identical staging retry and sealed stream integrity."""

from hashlib import sha256
import unittest
from unittest.mock import Mock

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._write import (
    KernelWriteError,
    PublicationUpload,
)


class PublicationUploadTests(unittest.TestCase):
    def test_retries_identical_bytes_and_seals_the_concatenated_stream(self):
        generation = "test"
        writer = Mock(instance_id="project")
        writer._write.side_effect = [
            KernelWriteError("first stage receipt lost"),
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
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(calls[0].args[0]["payload"], list(graph))
        self.assertEqual(calls[2].args[0]["payload"], list(atom))
        self.assertEqual(
            calls[3].args[0],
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
