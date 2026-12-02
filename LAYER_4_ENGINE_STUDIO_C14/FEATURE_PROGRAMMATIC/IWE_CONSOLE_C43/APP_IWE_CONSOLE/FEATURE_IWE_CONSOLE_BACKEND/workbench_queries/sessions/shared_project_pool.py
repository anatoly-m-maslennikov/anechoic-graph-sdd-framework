"""Bounded warm native gateways for the shared host MCP."""

from __future__ import annotations

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

import asyncio
from concurrent.futures import CancelledError as FutureCancelledError
from dataclasses import field
import sys
from typing import Any, Callable

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared import (
    report_failure,
)


class ProjectCapacityError(RuntimeError):
    """A request cannot load another Project without exceeding the host cap."""


@dataclass(config=ConfigDict(strict=True, extra="forbid"))
class LoadedProject:
    selection: Any
    gateway: Any
    in_flight: int = 0
    touched: int = 0
    root_identity: tuple[int, int] | None = None
    adoption_lock: Any = field(default_factory=asyncio.Lock)


class SharedProjectPool:
    """Keep only a bounded number of initialized per-Project gateways warm."""

    def __init__(
        self, max_loaded_projects: int, gateway_factory: Callable[..., Any]
    ) -> None:
        self.max_loaded_projects = max_loaded_projects
        self.gateway_factory = gateway_factory
        self._entries: dict[str, LoadedProject] = {}
        self._pending: set[str] = set()
        self._pending_tasks: dict[str, asyncio.Task[Any] | None] = {}
        self._closed = False
        self._clock = 0
        self._lock = asyncio.Lock()

    @staticmethod
    def _key(selection: Any) -> str:
        return str(selection.root)

    def _touch(self, entry: LoadedProject) -> None:
        self._clock += 1
        entry.touched = self._clock

    @staticmethod
    def _stderr(message: str) -> None:
        try:
            sys.stderr.write(message)
            sys.stderr.flush()
        except FutureCancelledError:
            raise
        except Exception:
            pass

    def _report(
        self, selection: Any | None, error: Exception, operation: str
    ) -> None:
        _, secondary = report_failure(
            None,
            error,
            component="MCP_POOL",
            operation=operation,
        )
        if secondary is not None:
            self._stderr("anechoic: technical diagnostics unavailable\n")

    async def _close_gateway(
        self, selection: Any | None, gateway: Any, operation: str
    ) -> None:
        closing = asyncio.create_task(gateway.close())
        try:
            await asyncio.shield(closing)
        except asyncio.CancelledError:
            await asyncio.shield(closing)
            raise
        except FutureCancelledError:
            raise
        except Exception as error:
            self._report(selection, error, operation)

    async def _cleanup_gateway(
        self, selection: Any, gateway: Any, operation: str
    ) -> None:
        if gateway is not None:
            await self._close_gateway(selection, gateway, operation)

    async def _reserve(
        self, selection: Any
    ) -> tuple[str, LoadedProject | None, LoadedProject | None]:
        key = self._key(selection)
        evicted = None
        current = asyncio.current_task()
        async with self._lock:
            if self._closed:
                raise ProjectCapacityError("Project gateway pool is closed")
            entry = self._entries.get(key)
            if entry is not None:
                entry.in_flight += 1
                self._touch(entry)
                return key, entry, None
            if key in self._pending:
                raise ProjectCapacityError(
                    "Selected Project gateway is initializing"
                )
            if (
                len(self._entries) + len(self._pending)
                >= self.max_loaded_projects
            ):
                idle = [
                    item
                    for item in self._entries.values()
                    if item.in_flight == 0
                ]
                if not idle:
                    raise ProjectCapacityError(
                        "All loaded Project gateways are busy"
                    )
                evicted = min(idle, key=lambda item: item.touched)
                del self._entries[self._key(evicted.selection)]
            self._pending.add(key)
            self._pending_tasks[key] = current
        return key, entry, evicted

    async def acquire(self, selection: Any) -> LoadedProject:
        "Reserve a gateway, evicting only an idle least-recently-used entry."
        key, entry, evicted = await self._reserve(selection)
        if entry is not None:
            return entry
        gateway = None
        try:
            if evicted is not None:
                await self._close_gateway(
                    evicted.selection,
                    evicted.gateway,
                    "shared_project_pool.eviction_close",
                )
            gateway = self.gateway_factory(selection.root, selection=selection)
            await gateway.initialize()
            return await self._store(selection, key, gateway)
        except asyncio.CancelledError, FutureCancelledError:
            await self._cleanup_gateway(
                selection, gateway, "shared_project_pool.cancelled_close"
            )
            raise
        except Exception as error:
            await self._cleanup_gateway(
                selection, gateway, "shared_project_pool.failure_close"
            )
            self._report(selection, error, "shared_project_pool.initialize")
            raise
        except BaseException:
            await self._cleanup_gateway(
                selection, gateway, "shared_project_pool.failure_close"
            )
            raise
        finally:
            async with self._lock:
                self._pending.discard(key)
                self._pending_tasks.pop(key, None)

    async def _store(
        self, selection: Any, key: str, gateway: Any
    ) -> LoadedProject:
        async with self._lock:
            if self._closed:
                raise ProjectCapacityError("Project gateway pool is closed")
            try:
                info = selection.root.stat()
                identity = (info.st_dev, info.st_ino)
            except OSError:
                identity = None
            entry = LoadedProject(
                selection, gateway, in_flight=1, root_identity=identity
            )
            self._touch(entry)
            self._entries[key] = entry
            return entry

    async def acquire_cached(self, root: Any) -> LoadedProject | None:
        "Lease a Project without re-reading its declarations."
        async with self._lock:
            if self._closed:
                raise ProjectCapacityError("Project gateway pool is closed")
            entry = self._entries.get(str(root))
            if entry is None:
                return None
            info = root.stat()
            if entry.root_identity != (info.st_dev, info.st_ino):
                raise ProjectCapacityError("Selected Project root has changed")
            entry.in_flight += 1
            self._touch(entry)
            return entry

    async def adopt_selected(self, entry, selection, install):
        async with self._lock:
            root = selection.root
            if (
                self._closed
                or self._entries.get(str(root)) is not entry
                or entry.in_flight < 1
            ):
                raise ProjectCapacityError(
                    "Selected Project gateway lease was retired"
                )
            info = root.stat()
            if root.resolve(strict=True) != root or entry.root_identity != (
                info.st_dev,
                info.st_ino,
            ):
                raise ProjectCapacityError("Selected Project root has changed")
            install()
            entry.selection = selection

    async def release(self, entry: LoadedProject) -> None:
        async with self._lock:
            if entry.in_flight < 1:
                raise RuntimeError(
                    "Project gateway lease was already released"
                )
            entry.in_flight -= 1
            self._touch(entry)

    async def close(self) -> None:
        current = asyncio.current_task()
        async with self._lock:
            if self._closed:
                return
            self._closed = True
            entries, self._entries = list(self._entries.values()), {}
            pending = [
                task
                for task in self._pending_tasks.values()
                if task is not None and task is not current
            ]
        for task in pending:
            if not task.done():
                task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        async with self._lock:
            self._pending.clear()
            self._pending_tasks.clear()
        await asyncio.gather(
            *(
                self._close_gateway(
                    entry.selection, entry.gateway, "shared_project_pool.close"
                )
                for entry in entries
            )
        )

    def status(self) -> dict[str, object]:
        return {
            "loaded_projects": len(self._entries),
            "max_loaded_projects": self.max_loaded_projects,
            "loaded_project_processes": [
                {"instance_id": entry.selection.instance_id, "pid": pid}
                for entry in self._entries.values()
                if (pid := getattr(entry.gateway, "pid", None)) is not None
            ],
        }


__all__ = ["LoadedProject", "ProjectCapacityError", "SharedProjectPool"]
