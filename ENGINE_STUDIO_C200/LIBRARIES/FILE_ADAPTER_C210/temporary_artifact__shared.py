"""Write one confirmed disposable artifact beneath an admitted Project root."""

import os
from contextlib import contextmanager, suppress
from pathlib import Path
from uuid import uuid4

from ._file_adapter_temporary_boundary import validate_directory_components


class TemporaryArtifactError(RuntimeError):
    """A disposable Project artifact could not be written."""


@contextmanager
def _directory(root, relative):
    directory = root / relative
    try:
        validate_directory_components(root, directory)
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        descriptor = os.open(root, flags)
        try:
            for component in relative.parts:
                with suppress(FileExistsError):
                    os.mkdir(component, dir_fd=descriptor)
                child = os.open(component, flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = child
            yield descriptor
        finally:
            os.close(descriptor)
    except (OSError, RuntimeError, ValueError) as error:
        raise TemporaryArtifactError("temporary artifact delivery failed") from error


def write_utf8_artifact(root, relative_directory, suffix, content):
    """Write one UTF-8 artifact under an already admitted temporary scope."""
    if (
        not isinstance(root, Path)
        or not root.is_absolute()
        or not isinstance(relative_directory, Path)
        or relative_directory.is_absolute()
        or not isinstance(suffix, str)
        or not suffix.startswith(".")
        or not isinstance(content, str)
    ):
        raise TemporaryArtifactError("invalid temporary artifact scope")
    filename = f"{uuid4().hex}{suffix}"
    try:
        with _directory(root, relative_directory) as directory:
            descriptor = os.open(
                filename,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o644,
                dir_fd=directory,
            )
            try:
                with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as stream:
                    stream.write(content)
            except BaseException:
                os.unlink(filename, dir_fd=directory)
                raise
    except (OSError, RuntimeError, ValueError) as error:
        raise TemporaryArtifactError("temporary artifact delivery failed") from error
    return {"path": (relative_directory / filename).as_posix()}
