"""C211's production read port over the C210 File Adapter."""

import stat
from pathlib import Path

from ENGINE_STUDIO_C200.LIBRARIES.FILE_ADAPTER_C210.file_adapter__shared import (
    CEILINGS,
    LimitReached,
    ReadContext,
)

from ._capture import capture_carriers
from ._types import Capture


def _absolute(path):
    result = Path(path)
    if not result.is_absolute() or ".." in result.parts or str(result) != path:
        raise OSError("Expected a canonical absolute path from the watcher")
    return result


def _expected_paths(changes):
    expected = set()
    for change in changes:
        if change.kind in ("removed", "renamed"):
            expected.discard(change.path)
        if change.kind != "removed":
            expected.add(
                change.to_path if change.kind == "renamed" else change.path
            )
    return expected


class FileCapture:
    """Read only the issued roots. Never mint a watcher admission or claim completeness from the request."""

    def __init__(self, watcher):
        self.watcher = watcher

    def _reader(self):
        roots = [_absolute(root) for root in self.watcher.coverage]
        return ReadContext(
            roots=[str(root) for root in roots],
            limits={"timeout_seconds": CEILINGS["timeout_seconds"]},
        )

    def _inventory(self, reader):
        versions = {}
        paths = set()
        for root in self.watcher.roots:
            paths.update(
                str(path)
                for path in reader.inventory(
                    _absolute(root), versions=versions
                )
            )
        if (exact := self.watcher.project_declaration) is not None:
            reader.checkpoint()
            info = reader.allowed(_absolute(exact)).lstat()
            if not stat.S_ISREG(info.st_mode):
                raise OSError(
                    "The admitted Project Declaration is not a regular file"
                )
            paths.add(exact)
            versions[exact] = reader.version(info)
        return paths, versions

    def initial_paths(self):
        """Enumerate a proposed initial batch for the owner of the admitted watcher."""
        try:
            paths, _ = self._inventory(self._reader())
        except LimitReached as error:
            raise OSError(
                "ANECHOIC source inventory exceeded its read budget"
            ) from error
        return tuple(sorted(paths))

    def __call__(self, request):
        try:
            return self._capture(request)
        except LimitReached as error:
            raise OSError(
                "ANECHOIC source capture exceeded its read budget"
            ) from error

    def _capture(self, request):
        if (
            request.scope != self.watcher.scope
            or request.watcher_id != self.watcher.watcher_id
        ):
            raise OSError("Capture request is not for the bound watcher")
        reader = self._reader()
        initial_inventory = (
            self._inventory(reader) if request.phase == "foreground" else None
        )
        if initial_inventory is not None:
            paths, observed_versions = initial_inventory
            if paths != _expected_paths(request.changes):
                return Capture(())
        else:
            observed_versions = None

        def read(path):
            canonical = _absolute(path)
            raw = reader.read(canonical)
            if raw is None:
                raise OSError(
                    "The File Adapter did not return the admitted carrier"
                )
            if observed_versions is not None and reader.versions.get(
                path
            ) != observed_versions.get(path):
                raise OSError("ANECHOIC source changed after enumeration")
            return raw

        captured = capture_carriers(
            request,
            read,
            enumerated_roots=(
                self.watcher.coverage
                if observed_versions is not None
                else None
            ),
        )
        if (
            initial_inventory is not None
            and self._inventory(reader) != initial_inventory
        ):
            raise OSError("ANECHOIC source inventory changed during capture")
        return captured
