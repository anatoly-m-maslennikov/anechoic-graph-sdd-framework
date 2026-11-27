"""Validate and copy bound inputs for a disposable canary."""

from errno import ENOTEMPTY
from hashlib import file_digest, sha256
import os
from pathlib import Path
import re
import stat

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import ARCHIVE_DIRECTORY  # fmt: skip


_RUNTIME_SETTINGS = Path(".anechoic_runtime/anechoic_runtime_settings.toml")
_RUNTIME_SETTINGS_LIMIT = 65536


class CanaryError(Exception):
    """The candidate canary cannot be verified safely."""


def _ignored(name: str, skip_archives: bool = False) -> bool:
    return (
        name == ".DS_Store"
        or name.startswith(".env")
        or name.endswith(".env")
        or (skip_archives and name == ARCHIVE_DIRECTORY)
    )


def _workspace(root: Path, package: Path, run_id: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", run_id or ""):
        raise CanaryError("canary-run-id-invalid")
    if not package.is_absolute():
        raise CanaryError("canary-package-invalid")
    staging = package.parent
    owner = root / ".anechoic_tmp" / "simple_local_release"
    if (
        package.name != "package"
        or staging.parent != owner
        or not staging.name.startswith(run_id + "-")
    ):
        raise CanaryError("canary-package-invalid")
    for path in (root, root / ".anechoic_tmp", owner, staging, package):
        mode = path.lstat().st_mode
        if not stat.S_ISDIR(mode) or path.is_symlink():
            raise CanaryError("canary-workspace-unsafe")
    info = staging.stat()
    if info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise CanaryError("canary-workspace-unsafe")
    return staging


def _selection(value: object) -> dict:
    fields = {
        "control_root",
        "manifest_path",
        "manifest_ref",
        "manifest_sha256",
        "project_name",
        "project_prefix",
        "query_enabled",
    }
    if (
        not isinstance(value, dict)
        or set(value) - {"runtime_settings_sha256"} != fields
    ):
        raise CanaryError("local-release-canary-selection-invalid")
    runtime_digest = value.get("runtime_settings_sha256")
    if runtime_digest is not None and (
        not isinstance(runtime_digest, str)
        or re.fullmatch(r"[0-9a-f]{64}", runtime_digest) is None
    ):
        raise CanaryError("local-release-canary-selection-invalid")
    _validate_selection_fields(value)
    return value


def _validate_selection_fields(value):
    control, manifest = value["control_root"], value["manifest_path"]
    name, prefix, ref, digest = (
        value[key]
        for key in (
            "project_name",
            "project_prefix",
            "manifest_ref",
            "manifest_sha256",
        )
    )
    if (
        not all(
            isinstance(item, str)
            for item in (control, manifest, name, prefix, ref, digest)
        )
        or not name.strip()
        or re.fullmatch(r"[A-Z]+", prefix) is None
        or re.fullmatch(re.escape(prefix) + r"-S-[0-9]+@[1-9][0-9]*", ref)
        is None
        or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        or type(value["query_enabled"]) is not bool
        or control
        not in {f".anechoic_{name.casefold()}", f"_anechoic_{name.casefold()}"}
        or len(Path(control).parts) != 1
        or Path(control).as_posix() != control
        or Path(manifest).as_posix() != manifest
        or Path(manifest).parent not in {Path("."), Path(control)}
        or not Path(manifest).name.startswith(ref.split("@")[0] + "-")
    ):
        raise CanaryError("local-release-canary-selection-invalid")


def _verify_manifest(root: Path, selection: dict) -> None:
    manifest = root / selection["manifest_path"]
    if (
        manifest.parent.is_symlink()
        or manifest.is_symlink()
        or not manifest.is_file()
    ):
        raise CanaryError("local-release-canary-manifest-changed")
    with manifest.open("rb") as stream:
        if (
            file_digest(stream, "sha256").hexdigest()
            != selection["manifest_sha256"]
        ):
            raise CanaryError("local-release-canary-manifest-changed")


def _runtime_settings(root: Path) -> bytes | None:
    source = root / _RUNTIME_SETTINGS
    try:
        directory = os.open(
            source.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        )
        try:
            fd = os.open(
                source.name,
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=directory,
            )
        finally:
            os.close(directory)
    except FileNotFoundError:
        return None
    except OSError as error:
        raise CanaryError(
            "local-release-canary-runtime-settings-unsafe"
        ) from error
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise CanaryError("local-release-canary-runtime-settings-unsafe")
        data = stream.read(_RUNTIME_SETTINGS_LIMIT + 1)
    if len(data) > _RUNTIME_SETTINGS_LIMIT:
        raise CanaryError("local-release-canary-runtime-settings-too-large")
    return data


def _copy_runtime_settings(root: Path, project: Path, selection: dict) -> None:
    data = _runtime_settings(root)
    observed = sha256(data).hexdigest() if data is not None else None
    if (
        "runtime_settings_sha256" in selection
        and observed != selection["runtime_settings_sha256"]
    ):
        raise CanaryError("local-release-canary-runtime-settings-changed")
    destination = project / _RUNTIME_SETTINGS
    if (
        destination.parent.is_symlink()
        or destination.exists()
        or destination.is_symlink()
    ):
        raise CanaryError("local-release-canary-runtime-settings-unsafe")
    if data is not None:
        destination.parent.mkdir(exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(data)


def _remove_late_finder_metadata(function, path, error) -> None:
    if function is not os.rmdir or getattr(error, "errno", None) != ENOTEMPTY:
        raise error
    directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        name = ".DS_Store"
        if os.listdir(directory) != [name] or not stat.S_ISREG(
            os.stat(name, dir_fd=directory, follow_symlinks=False).st_mode
        ):
            raise error
        os.unlink(name, dir_fd=directory)
    finally:
        os.close(directory)
    os.rmdir(path)
