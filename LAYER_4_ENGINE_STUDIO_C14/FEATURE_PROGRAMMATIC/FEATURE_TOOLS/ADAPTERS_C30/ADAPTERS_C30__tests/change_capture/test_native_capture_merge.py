"""Verify addressed merge parity against the Current capture implementation."""

from dataclasses import fields
from io import BytesIO
import json
from pathlib import PurePosixPath
import subprocess
import sys
from unittest import TestCase

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__tests.ADAPTERS_C30__tests__shared import (
    NativeCaptureFixture,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_merge__pub import (
    delta_prior,
    merge_delta,
    read_capture_delta,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.native_source_rows__pub import (
    capture_native,
)


class NativeCaptureMergeTests(NativeCaptureFixture, TestCase):
    def merged(self, previous, *changed):
        paths = {
            PurePosixPath(path.relative_to(self.root).as_posix())
            for path in changed
        }
        request = {
            "operation": "capture_delta",
            "binding": {
                "root": str(self.root),
                "control_root": self.control.name,
                "manifest_path": self.manifest.relative_to(
                    self.root
                ).as_posix(),
                "manifest_sha256": self.selection.manifest_sha256,
                "project_prefix": self.selection.project_prefix,
            },
            "paths": sorted(map(str, paths)),
            "prior": delta_prior(previous, self.root, self.manifest, paths),
        }
        module = (
            "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture."
            "native_capture_process"
        )
        response = subprocess.run(
            [sys.executable, "-B", "-m", module],
            input=json.dumps(request).encode() + b"\n",
            capture_output=True,
        )
        self.assertEqual(0, response.returncode, response.stderr)
        stream = BytesIO(response.stdout)
        self.assertEqual(
            {"result": "capture_delta"}, json.loads(stream.readline())
        )
        updated = merge_delta(
            previous,
            read_capture_delta(stream),
            self.root,
            self.manifest,
            None,
        )
        self.assertEqual(b"", stream.read())
        expected = capture_native(
            self.selection, previous=previous, paths=paths
        )
        for field in fields(expected):
            self.assertEqual(
                getattr(expected, field.name),
                getattr(updated, field.name),
                field.name,
            )
        return updated

    def test_retains_unchanged_carriers_edits_and_removed_directory(self):
        edited = self.write("AN-T-12--case.md", "AN-T-12", "active", 1)
        removed = self.write(
            "deleted/AN-T-13--case.md", "AN-T-13", "active", 1
        )
        self.write("AN-T-14--case.md", "AN-T-14", "active", 1)
        previous = capture_native(self.selection)
        previous = self.merged(previous, edited)
        edited.write_text(edited.read_text().replace("Example", "Changed"))
        removed.unlink()
        removed.parent.rmdir()
        self.merged(previous, edited, removed.parent)

    def test_new_duplicate_is_admitted_against_unchanged_rows(self):
        self.write("AN-T-12--one.md", "AN-T-12", "active", 1)
        previous = capture_native(self.selection)
        duplicate = self.write("AN-T-12--two.md", "AN-T-12", "active", 1)
        merged = self.merged(previous, duplicate)
        self.assertIn(
            "duplicate_revision",
            {issue["code"] for issue in merged.ingestion_issues},
        )
