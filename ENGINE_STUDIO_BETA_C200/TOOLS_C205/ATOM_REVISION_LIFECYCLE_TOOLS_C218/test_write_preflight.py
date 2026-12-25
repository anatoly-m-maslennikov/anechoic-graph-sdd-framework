"""Check the actual C218 writer boundary, not a report of planned checks."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.project_mount_grant import (
    ProjectWriteDenied,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.transaction import (
    TRANSACTION,
)

from .decision_files import Writer, WriteScope
from .write_preflight import ExactCreate, WritePreflight


class EffectAdmission(TestCase):
    def make_writer(self, scratch, recheck):
        root = Path(scratch).resolve()
        control = root / "control"
        control.mkdir()
        admission = WritePreflight(recheck)
        writer = Writer(
            root,
            control,
            WriteScope(control, root / TRANSACTION.parent),
            admission,
        )
        return root, writer, admission

    def test_candidate_binding_and_single_dispatch(self):
        with TemporaryDirectory() as scratch:
            recheck = Mock()
            root, writer, admission = self.make_writer(scratch, recheck)
            header, body = {"atom_id": "AN-S-1"}, "## Summary\n\nChecked\n"
            result = root / "control/candidate.md"
            with self.assertRaisesRegex(ValueError, "unused checked"):
                writer.create(result, header, body)
            admission.checked(writer.encode(header, body))
            with self.assertRaisesRegex(ValueError, "unused checked"):
                writer.create(result, header, "different candidate")
            self.assertFalse(result.exists())
            self.assertEqual(writer.create(result, header, body), result)
            self.assertEqual(result.read_bytes(), writer.encode(header, body))
            with self.assertRaisesRegex(ValueError, "unused checked"):
                writer.create(root / "control/second.md", header, body)
            recheck.assert_called_once()

    def test_stale_subject_refusal_never_enters_file_write(self):
        with TemporaryDirectory() as scratch:
            recheck = Mock(side_effect=ValueError("stale Model basis"))
            root, writer, admission = self.make_writer(scratch, recheck)
            result = root / "control/candidate.md"
            admission.checked(writer.encode({}, "checked"))
            with self.assertRaisesRegex(ValueError, "stale Model basis"):
                writer.create(result, {}, "checked")
            with self.assertRaisesRegex(ValueError, "unused checked"):
                writer.create(result, {}, "checked")
            self.assertFalse(result.exists())
            recheck.assert_called_once()

    def test_exact_create_binds_path_requires_guard_and_preserves_source(self):
        with TemporaryDirectory() as scratch:
            recheck = Mock()
            root, writer, admission = self.make_writer(scratch, recheck)
            source = Path("control/source.md")
            destination = Path("control/draft.md")
            (root / source).write_bytes(b"original")
            admission.checked_create(
                writer.encode({}, "draft"),
                ExactCreate(destination, source, b"original"),
            )
            with self.assertRaisesRegex(
                ValueError, "exact destination and the writer guard"
            ):
                writer.create(destination, {}, "draft")
            with writer.guard(lambda: None):
                with self.assertRaisesRegex(
                    ValueError, "exact destination and the writer guard"
                ):
                    writer.create(Path("control/other.md"), {}, "draft")
                with self.assertRaisesRegex(
                    ValueError, "only admits a guarded create"
                ):
                    admission.admit(writer.encode({}, "draft"))
                recheck.assert_not_called()
                self.assertEqual(
                    writer.create(root / destination, {}, "draft"),
                    root / destination,
                )
            self.assertEqual((root / source).read_bytes(), b"original")
            self.assertEqual(
                (root / destination).read_bytes(), writer.encode({}, "draft")
            )
            self.assertEqual(
                set((root / "control").iterdir()),
                {root / source, root / destination},
            )
            recheck.assert_called_once()

    def test_exact_create_rechecks_source_and_destination_after_publication_check(
        self,
    ):
        for change in ("source", "destination"):
            with self.subTest(change=change), TemporaryDirectory() as scratch:
                recheck = Mock()
                root, writer, admission = self.make_writer(scratch, recheck)
                source = Path("control/source.md")
                destination = Path("control/draft.md")
                target = root / (source if change == "source" else destination)
                recheck.side_effect = lambda target=target: target.write_bytes(
                    b"other!!!"
                )
                (root / source).write_bytes(b"original")
                admission.checked_create(
                    writer.encode({}, "draft"),
                    ExactCreate(destination, source, b"original"),
                )
                message = (
                    "source changed"
                    if change == "source"
                    else "destination is occupied"
                )
                with writer.guard(lambda: None):
                    with self.assertRaisesRegex(ValueError, message):
                        writer.create(destination, {}, "draft")
                    with self.assertRaisesRegex(ValueError, "unused checked"):
                        writer.create(destination, {}, "draft")
                if change == "source":
                    self.assertFalse((root / destination).exists())
                else:
                    self.assertEqual(
                        (root / destination).read_bytes(), b"other!!!"
                    )
                    self.assertEqual((root / source).read_bytes(), b"original")

    def test_pending_transaction_seen_under_lock_is_not_recovered(self):
        with TemporaryDirectory() as scratch:
            root, writer, _ = self.make_writer(scratch, Mock())
            pending = root / TRANSACTION
            marker = pending / "prior-state"

            def preflight():
                pending.mkdir(parents=True)
                marker.write_bytes(b"unsettled")

            with (
                self.assertRaisesRegex(
                    ProjectWriteDenied, "separate settlement"
                ),
                writer.guard(preflight),
            ):
                self.fail("Unsettled effect must block a new file write")
            self.assertEqual(marker.read_bytes(), b"unsettled")
