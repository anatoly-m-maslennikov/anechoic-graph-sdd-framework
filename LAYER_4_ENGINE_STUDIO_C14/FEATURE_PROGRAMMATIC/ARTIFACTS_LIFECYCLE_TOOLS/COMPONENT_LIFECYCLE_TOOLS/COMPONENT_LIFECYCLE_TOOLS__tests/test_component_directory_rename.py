"""Exercise the C114 directory writer against forged grants and path races."""

from dataclasses import replace
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
    ComponentRename,
    rename_component_directory,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.directory_writer import (
    ComponentDirectoryGrant,
    _rename_exclusive,
)

_WRITER = "FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.directory_writer"


def directory_witness(path):
    info = path.stat()
    return f"{info.st_dev}:{info.st_ino}"


class ComponentDirectoryRenameTests(TestCase):
    def test_component_grant_checks_project_and_both_paths(self):
        tmp_path = Path(self.enterContext(TemporaryDirectory()))
        control = PurePosixPath("control")
        source = control / "OLD_C14"
        destination = control / "alias" / "NEW_C14"
        (tmp_path / source).mkdir(parents=True)
        outside = tmp_path / "outside"
        outside.mkdir()
        (tmp_path / control / "alias").symlink_to(outside)
        basis = ("source", "catalog")
        plan = ComponentRename(
            "first",
            "C14",
            source,
            destination,
            directory_witness(tmp_path / source),
        )
        selection = Mock(
            root=tmp_path,
            instance_id="first",
            manifest_sha256="manifest",
            control_relative=control,
            parameters={
                "project": {
                    "component_destinations": {
                        "C14": destination.relative_to(control).as_posix(),
                    }
                },
            },
        )
        grant = ComponentDirectoryGrant(
            tmp_path, "first", "manifest", "C14", source, destination, basis
        )
        for invalid in (
            replace(grant, project="second"),
            replace(grant, manifest_sha256="different"),
            replace(grant, destination=control / "OTHER_C14"),
            replace(grant, source=control / "OTHER_C14"),
            replace(grant, basis=("other", "catalog")),
        ):
            with self.assertRaisesRegex(ValueError, "grant differs"):
                rename_component_directory(
                    plan, basis, grant=invalid, selection=selection
                )
        with self.assertRaisesRegex(
            ValueError, "lacks admitted Project authority"
        ):
            rename_component_directory(
                plan,
                basis,
                grant=grant,
                selection=Mock(
                    root=selection.root,
                    instance_id=selection.instance_id,
                    manifest_sha256=selection.manifest_sha256,
                    control_relative=selection.control_relative,
                    parameters={},
                ),
            )
        with self.assertRaises(OSError):
            rename_component_directory(
                plan, basis, grant=grant, selection=selection
            )
        assert (tmp_path / source).is_dir()
        assert list(outside.iterdir()) == []

    def test_same_device_mount_alias_is_denied(self):
        tmp_path = Path(self.enterContext(TemporaryDirectory()))
        from os import fstat

        control = PurePosixPath("control")
        source = control / "OLD_C14"
        destination = control / "alias" / "NEW_C14"
        (tmp_path / source).mkdir(parents=True)
        (tmp_path / destination.parent).mkdir()
        alias_inode = (tmp_path / destination.parent).stat().st_ino
        self.enterContext(
            patch(
                _WRITER + "._mount_id",
                lambda fd: (
                    "alias" if fstat(fd).st_ino == alias_inode else "project"
                ),
            )
        )
        basis = ("source", "catalog")
        plan = ComponentRename(
            "first",
            "C14",
            source,
            destination,
            directory_witness(tmp_path / source),
        )
        selection = Mock(
            root=tmp_path,
            instance_id="first",
            manifest_sha256="manifest",
            control_relative=control,
            parameters={
                "project": {
                    "component_destinations": {
                        "C14": destination.relative_to(control).as_posix(),
                    }
                },
            },
        )
        grant = ComponentDirectoryGrant(
            tmp_path, "first", "manifest", "C14", source, destination, basis
        )
        with self.assertRaisesRegex(ValueError, "crosses a mount"):
            rename_component_directory(
                plan, basis, grant=grant, selection=selection
            )
        assert (tmp_path / source).is_dir() and not (
            tmp_path / destination
        ).exists()

    def test_directory_collision_after_preflight_never_overwrites(self):
        tmp_path = Path(self.enterContext(TemporaryDirectory()))
        control = PurePosixPath("control")
        source, destination = control / "OLD_C14", control / "NEW_C14"
        (tmp_path / source).mkdir(parents=True)
        basis = ("source", "catalog")
        plan = ComponentRename(
            "first",
            "C14",
            source,
            destination,
            directory_witness(tmp_path / source),
        )
        selection = Mock(
            root=tmp_path,
            instance_id="first",
            manifest_sha256="manifest",
            control_relative=control,
            parameters={
                "project": {
                    "component_destinations": {
                        "C14": destination.relative_to(control).as_posix(),
                    }
                },
            },
        )
        grant = ComponentDirectoryGrant(
            tmp_path, "first", "manifest", "C14", source, destination, basis
        )
        exclusive_rename = _rename_exclusive

        def race(*args):
            (tmp_path / destination).mkdir()
            exclusive_rename(*args)

        self.enterContext(patch(_WRITER + "._rename_exclusive", race))
        with self.assertRaises(FileExistsError):
            rename_component_directory(
                plan, basis, grant=grant, selection=selection
            )
        assert directory_witness(tmp_path / source) == plan.witness
        assert (tmp_path / destination).is_dir()
        assert directory_witness(tmp_path / destination) != plan.witness
