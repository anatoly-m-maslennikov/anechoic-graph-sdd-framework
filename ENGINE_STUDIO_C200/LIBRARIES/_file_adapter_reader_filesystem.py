"""Inventory and currentness operations for bounded readers."""

import hashlib
import os
import stat
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
from os import stat_result
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ._file_adapter_io import (
    LimitReached,
    ReadFailure,
    open_regular,
    protected,
)


class InventoryReadError(OSError):
    def __init__(self, path, error):
        super().__init__(str(error))
        self.path = path


class _ReaderFilesystem:
    if TYPE_CHECKING:
        limits: dict[str, int]
        fingerprints: dict[str, str]
        versions: dict[str, tuple[int, ...]]
        metadata_inputs: set[str]
        inventories: dict[str, tuple[str, ...]]
        inventory_prunes: dict[str, Callable[[Path], bool]]
        shallow_inventories: dict[str, tuple[str, ...]]

        def checkpoint(self) -> None: ...
        def allowed(self, path: Path) -> Path: ...
        def _allowed_lexical(self, path: Path) -> Path: ...
        def _open_input(self, path: Path) -> tuple[Path, int]: ...
        def read(self, path: Path, *, remember: bool) -> bytes: ...
        @staticmethod
        def version(info: stat_result) -> tuple[int, ...]: ...

    def _inspect_inventory(
        self, path: Path, versions: dict[str, tuple[int, ...]] | None
    ) -> tuple[Path, stat_result | None]:
        self.checkpoint()
        try:
            return path, path.lstat()
        except FileNotFoundError, NotADirectoryError:
            if versions is not None:
                raise
            return path, None
        except OSError as error:
            raise InventoryReadError(path, error) from error

    def inventory(
        self,
        root: Path,
        *,
        remember: bool = True,
        versions: dict[str, tuple[int, ...]] | None = None,
        prune: Callable[[Path], bool] | None = None,
    ) -> list[Path]:
        root = self.allowed(root)
        pending = [root]
        found: list[Path] = []
        limit = self.limits.get("max_candidates")

        with ThreadPoolExecutor(max_workers=8) as pool:
            while pending:
                batch = pending[-128:]
                del pending[-128:]

                def inspect(path: Path) -> tuple[Path, stat_result | None]:
                    return self._inspect_inventory(path, versions)

                ordered = reversed(batch)
                inspected = (
                    pool.map(inspect, ordered)
                    if len(batch) >= 16
                    else map(inspect, ordered)
                )
                for path, info in inspected:
                    mode = info.st_mode if info is not None else 0
                    if stat.S_ISDIR(mode):
                        if prune is not None and prune(path):
                            continue
                        self._inventory_directory(path, pending)
                    elif (
                        stat.S_ISLNK(mode)
                        or path.suffix.lower() == ".md"
                        or protected(path)
                    ):
                        found.append(path)
                        if versions is not None and info is not None:
                            versions[str(path)] = self.version(info)
                    if limit is not None and len(found) > limit:
                        raise LimitReached("max_candidates")
        names = tuple(sorted(str(path) for path in found))
        if remember:
            self._remember_inventory(root, names, prune)
        return [Path(name) for name in names]

    def _remember_inventory(self, root, names, prune):
        self.inventories[str(root)] = names
        if prune is not None:
            self.inventory_prunes[str(root)] = prune
        else:
            self.inventory_prunes.pop(str(root), None)

    def _inventory_directory(self, path, pending):
        try:
            self.allowed(path)
            descriptor = open_regular(path, directory=True)
            try:
                with os.scandir(descriptor) as entries:
                    for entry in entries:
                        self.checkpoint()
                        if entry.name != ".DS_Store":
                            pending.append(path / entry.name)
                        if (
                            "max_candidates" in self.limits
                            and len(pending) > 1_000_000
                        ):
                            raise ReadFailure(
                                "Directory traversal exceeds host ceiling."
                            )
            finally:
                os.close(descriptor)
        except OSError as error:
            raise InventoryReadError(path, error) from error

    def discover(self, roots: list[str]) -> list[Path]:
        found = set()
        limit = self.limits.get("max_candidates")
        for root in sorted(roots):
            found.update(self.inventory(Path(root)))
            if limit is not None and len(found) > limit:
                raise LimitReached("max_candidates")
        return sorted(found)

    def inventory_shallow(
        self, root: Path, *, remember: bool = True
    ) -> list[Path]:
        root = self.allowed(root)
        descriptor = open_regular(root, directory=True)
        try:
            names = []
            limit = self.limits.get("max_candidates")
            with os.scandir(descriptor) as entries:
                for count, entry in enumerate(entries, 1):
                    self.checkpoint()
                    if limit is not None and count > limit:
                        raise LimitReached("max_candidates")
                    if entry.name.endswith(".md"):
                        names.append(str(root / entry.name))
        finally:
            os.close(descriptor)
        members = tuple(sorted(names))
        if remember:
            self.shallow_inventories[str(root)] = members
        return [Path(name) for name in members]

    def currentness(self) -> dict[str, Any]:
        affected: list[dict[str, str]] = []
        for name, digest in sorted(self.fingerprints.items()):
            try:
                current = hashlib.sha256(
                    self.read(Path(name), remember=False)
                ).hexdigest()
            except OSError:
                current = ""
            if current != digest:
                affected.append({"path": name, "sha256": digest})
        for name, version in sorted(self._observed_versions().items()):
            if version != self.versions[name]:
                affected.append({"path": name})
        for root, members in sorted(self.inventories.items()):
            try:
                names = tuple(
                    str(path)
                    for path in self.inventory(
                        Path(root),
                        remember=False,
                        prune=self.inventory_prunes.get(root),
                    )
                )
            except OSError:
                names = None
            if names != members:
                affected.append({"path": root})
        self._check_shallow_inventories(affected)
        return {
            "state": "changed" if affected else "unchanged",
            "affected_inputs": affected,
        }

    def _check_shallow_inventories(self, affected):
        for root, members in sorted(self.shallow_inventories.items()):
            try:
                names = tuple(
                    str(path)
                    for path in self.inventory_shallow(
                        Path(root), remember=False
                    )
                )
            except OSError:
                names = None
            if names != members:
                affected.append({"path": root})

    def _observed_versions(self) -> dict[str, tuple[int, ...] | None]:
        observed = {}
        paths = sorted(
            map(Path, self.metadata_inputs),
            key=lambda path: (path.parent, path.name),
        )
        for parent, siblings in groupby(paths, key=lambda path: path.parent):
            members = list(siblings)
            try:
                observed.update(self._directory_versions(parent, members))
            except OSError:
                observed.update(
                    (str(path), self._input_version(path)) for path in members
                )
        return observed

    def _directory_versions(
        self, parent: Path, paths: list[Path]
    ) -> dict[str, tuple[int, ...] | None]:
        descriptor = open_regular(
            self._allowed_lexical(parent), directory=True
        )
        try:

            def observe(path):
                self._allowed_lexical(path)
                info = os.stat(
                    path.name, dir_fd=descriptor, follow_symlinks=False
                )
                return str(path), self.version(info) if stat.S_ISREG(
                    info.st_mode
                ) else None

            with ThreadPoolExecutor(max_workers=8) as pool:
                observed = (
                    pool.map(observe, paths, buffersize=16)
                    if len(paths) >= 16
                    else map(observe, paths)
                )
                versions = dict(observed)
            check = open_regular(parent, directory=True)
            try:
                if not os.path.samestat(os.fstat(descriptor), os.fstat(check)):
                    raise ReadFailure(
                        "Input directory changed during verification."
                    )
            finally:
                os.close(check)
            return versions
        finally:
            os.close(descriptor)

    def _input_version(self, path: Path) -> tuple[int, ...] | None:
        try:
            _, descriptor = self._open_input(path)
            try:
                info = os.fstat(descriptor)
                return (
                    self.version(info) if stat.S_ISREG(info.st_mode) else None
                )
            finally:
                os.close(descriptor)
        except OSError:
            return None
