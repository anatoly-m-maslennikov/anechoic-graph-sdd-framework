"""Check the one-shot carrier capture process and its streamed payload."""

import json
import os
import subprocess
import sys
import unittest
from dataclasses import fields, replace
from io import BytesIO
from pathlib import PurePosixPath

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__tests.ADAPTERS_C30__tests__shared import (
    NativeCaptureFixture,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    read_lifecycle_capture,
    require_capture_binding,
    unpack_capture_value,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.native_source_rows__pub import (
    capture_native,
)

_MODULE = (
    "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture."
    "native_capture_process"
)


class NativeCaptureProcessTests(NativeCaptureFixture, unittest.TestCase):
    def test_broken_pipe_error_keeps_type_and_capture_identity(self):
        binding = {
            "root": str(self.root),
            "control_root": self.control.name,
            "manifest_path": self.manifest.relative_to(self.root).as_posix(),
            "manifest_sha256": self.selection.manifest_sha256,
            "project_prefix": "AN",
        }
        request = (
            json.dumps({"operation": "capture", "binding": binding}).encode()
            + b"\n"
        )
        with subprocess.Popen(
            [sys.executable, "-B", "-P", "-u", "-m", _MODULE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            process.stdout.close()
            process.stdout = None
            _, stderr = process.communicate(request)
            self.assertEqual(1, process.returncode, stderr)
        record = json.loads(stderr)
        self.assertEqual("BrokenPipeError", record["error"]["type"])
        self.assertEqual("[Errno 32] Broken pipe", record["error"]["message"])
        self.assertEqual(process.pid, record["capture_process"]["pid"])
        self.assertEqual(os.getpid(), record["capture_process"]["parent_pid"])

    def request(self, operation="capture", *, previous=None, **options):
        binding = {
            "root": str(self.root),
            "control_root": self.control.name,
            "manifest_path": self.manifest.relative_to(self.root).as_posix(),
            "manifest_sha256": self.selection.manifest_sha256,
            "project_prefix": "AN",
        }
        header = {"operation": operation, "binding": binding, **options}
        if previous is not None:
            version = previous.versions.get(str(self.manifest))
            header["manifest_version"] = (
                None if version is None else list(version)
            )
        data = json.dumps(header).encode() + b"\n"
        return subprocess.run(
            [sys.executable, "-B", "-m", _MODULE],
            input=data,
            capture_output=True,
            timeout=30,
        )

    def assert_capture(self, result, expected):
        self.assertEqual(0, result.returncode, result.stderr)
        stream = BytesIO(result.stdout)
        self.assertEqual({"result": "capture"}, json.loads(stream.readline()))
        capture = read_lifecycle_capture(stream)
        for field in fields(capture):
            self.assertEqual(
                getattr(expected, field.name),
                getattr(capture, field.name),
                field.name,
            )
        self.assertEqual(b"", stream.read())
        return capture

    def test_full_capture_preserves_all_fields(self):
        self.write("AN-T-12--case.md", "AN-T-12", "active", 1)
        self.assert_capture(self.request(), capture_native(self.selection))

    def test_publication_refuses_foreign_capture_metadata(self):
        capture = self.assert_capture(
            self.request(), capture_native(self.selection)
        )
        require_capture_binding(capture, self.selection, None)
        outside = self.root.parent / "other" / self.manifest.name
        foreign = replace(
            capture,
            versions={**capture.versions, str(outside): (1, 2, 3, 4)},
        )
        for candidate in (
            foreign,
            replace(capture, carrier_hashes={}),
            replace(capture, status_domains={"SPEC": {"active"}}),
        ):
            with self.subTest(candidate=candidate):
                with self.assertRaisesRegex(ValueError, "admitted Project"):
                    require_capture_binding(candidate, self.selection, None)

    def test_archive_scope(self):
        self.write("AN-T-12--current.md", "AN-T-12", "active", 2)
        archived = self.write(
            "09_archived/AN-S-20@1--old.md", "AN-S-20", "archived", 1
        )
        archive = archived.parent.relative_to(self.root).as_posix()
        expected = capture_native(
            self.selection, archive_roots=(archived.parent,)
        )
        self.assert_capture(self.request(archive_roots=[archive]), expected)

    def test_foreground_capture_returns_deferred_archive_roots(self):
        archived = self.write(
            "09_archived/AN-S-20@1--old.md", "AN-S-20", "archived", 1
        )
        roots = set()
        expected = capture_native(self.selection, defer_archives=roots)
        capture = self.assert_capture(
            self.request(defer_archives=[]),
            replace(
                expected,
                deferred_archives=(
                    archived.parent.relative_to(self.root).as_posix(),
                ),
            ),
        )
        self.assertNotIn(
            archived.relative_to(self.root).as_posix(), capture.carrier_hashes
        )

    def prior(self, capture):
        return {
            "paths": [row["source_path"] for row in capture.atoms]
            + list(capture.errors),
            "versions": {
                PurePosixPath(path).relative_to(self.root).as_posix(): list(
                    version
                )
                for path, version in capture.versions.items()
            },
            "hashes": capture.carrier_hashes,
            "classified": capture.classified_templates,
        }

    def delta(self, capture, paths):
        result = self.request(
            "capture_delta", paths=paths, prior=self.prior(capture)
        )
        self.assertEqual(0, result.returncode, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual({"result": "capture_delta"}, json.loads(lines.pop(0)))
        self.assertEqual(b"null", lines.pop())
        records = {}
        for line in lines:
            field, value = json.loads(line, object_hook=unpack_capture_value)
            records.setdefault(field, []).append(value)
        return records

    def test_delta_changed_reused_and_missing(self):
        first = self.write("AN-T-12--case.md", "AN-T-12", "active", 1)
        relative = first.relative_to(self.root).as_posix()
        previous = capture_native(self.selection)
        reused = self.delta(previous, [relative])
        self.assertEqual([relative], reused["reused"])
        self.assertNotIn("candidates", reused)
        first.write_text(first.read_text().replace("Example", "Changed"))
        changed = self.delta(previous, [relative])
        expected = capture_native(
            self.selection, previous=previous, paths={PurePosixPath(relative)}
        )
        row, edge = next(
            (row, edge)
            for row, edge in zip(expected.atoms, expected.containment)
            if row["source_path"] == relative
        )
        self.assertEqual([(relative, (row, edge))], changed["candidates"])
        self.assertEqual([relative], changed["addressed"])
        first.unlink()
        removed = self.delta(previous, [relative])
        self.assertEqual([relative], removed["removed"])

    def test_delta_removed_directory_and_invalid_carrier(self):
        one = self.write("nested/AN-S-10--one.md", "AN-S-10", "active", 1)
        two = self.write("nested/AN-S-11--two.md", "AN-S-11", "active", 1)
        previous = capture_native(self.selection)
        directory = one.parent.relative_to(self.root).as_posix()
        one.unlink()
        two.unlink()
        one.parent.rmdir()
        removed = self.delta(previous, [directory])
        self.assertEqual(
            sorted(
                [
                    one.relative_to(self.root).as_posix(),
                    two.relative_to(self.root).as_posix(),
                ]
            ),
            removed["removed"],
        )
        bad = self.control / "bad.md"
        bad.write_text("not an Atom")
        name = bad.relative_to(self.root).as_posix()
        errors = self.delta(previous, [name])
        self.assertEqual(name, errors["errors"][0][0])
        self.assertEqual(name, errors["issues"][0]["relative_path"])

    def test_delta_reuses_prior_error_and_rejects_bad_metadata(self):
        bad = self.control / "bad.md"
        bad.write_text("not an Atom")
        previous = capture_native(self.selection)
        name = bad.relative_to(self.root).as_posix()
        self.assertIn(name, previous.errors)
        reused = self.delta(previous, [name])
        self.assertEqual([name], reused["reused"])
        self.assertNotIn("errors", reused)
        prior = self.prior(previous)
        prior["versions"][name] = "invalid"
        rejected = self.request("capture_delta", paths=[name], prior=prior)
        self.assertNotEqual(0, rejected.returncode)
        self.assertEqual(b"", rejected.stdout)

    def test_delta_rejects_manifest_change(self):
        previous = capture_native(self.selection)
        self.manifest.write_bytes(self.manifest.read_bytes() + b"changed")
        result = self.request(
            "capture_delta", paths=[], prior=self.prior(previous)
        )
        self.assertNotEqual(0, result.returncode)
        self.assertEqual(
            "NativeManifestChanged", json.loads(result.stderr)["error"]["type"]
        )
        identity = json.loads(result.stderr)["capture_process"]
        self.assertGreater(identity["pid"], 0)
        self.assertEqual(os.getpid(), identity["parent_pid"])
        self.assertEqual(
            "NativeManifestChanged", json.loads(result.stdout)["error"]["type"]
        )

    def test_manifest_check_rejects_whole_prior_capture(self):
        binding = {
            "root": str(self.root),
            "control_root": self.control.name,
            "manifest_path": self.manifest.relative_to(self.root).as_posix(),
            "manifest_sha256": self.selection.manifest_sha256,
            "project_prefix": "AN",
        }
        header = {
            "operation": "check_manifest",
            "binding": binding,
            "previous": True,
        }
        result = subprocess.run(
            [sys.executable, "-B", "-m", _MODULE],
            input=json.dumps(header).encode() + b"\n",
            capture_output=True,
            timeout=30,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)

    def test_manifest_change_and_bad_scope_fail_closed(self):
        previous = self.assert_capture(
            self.request(), capture_native(self.selection)
        )
        check = self.request("check_manifest", previous=previous)
        self.assertEqual(0, check.returncode, check.stderr)
        self.assertIn(
            json.loads(check.stdout)["result"], {"verified", "unchanged"}
        )
        self.manifest.write_bytes(self.manifest.read_bytes() + b"changed")
        changed = self.request("check_manifest", previous=previous)
        self.assertNotEqual(0, changed.returncode)
        self.assertEqual(
            "NativeManifestChanged",
            json.loads(changed.stderr)["error"]["type"],
        )
        self.assertEqual(
            "NativeManifestChanged",
            json.loads(changed.stdout)["error"]["type"],
        )
        bad = self.request(
            "capture_delta", paths=["../other.md"], prior=self.prior(previous)
        )
        self.assertNotEqual(0, bad.returncode)
        self.assertEqual(b"", bad.stdout)


if __name__ == "__main__":
    unittest.main()
