"""A bounded, startup-time public Tool frontier for the shared MCP."""

from __future__ import annotations

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

import asyncio
import json
from concurrent.futures import CancelledError as FutureCancelledError
from dataclasses import field
from contextlib import suppress
from pathlib import Path
import os
from typing import Annotated, Any, Callable

from ...host_runtime_config import HostRuntimeConfig, resolve_host_project
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared import (
    FailureRecord,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    is_native_control_name,
)
from .project_tool_session import ToolProtocolError
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared import (
    report_failure,
)
from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    public_tool,
)

from .shared_tool_contract import ToolContract, contract_digest

MAX_PROJECT_CANDIDATES = 256


@dataclass(config=ConfigDict(strict=True, extra="forbid"))
class SharedToolFrontier:
    tools: Annotated[dict[str, ToolContract], InstanceOf()] = field(
        default_factory=dict
    )
    project_contracts: Annotated[dict[str, dict[str, str]], InstanceOf()] = (
        field(default_factory=dict)
    )
    quarantined: Annotated[set[str], InstanceOf()] = field(default_factory=set)
    warnings: Annotated[list[dict[str, str]], InstanceOf()] = field(
        default_factory=list
    )

    def warning(
        self, code: str, root: Path | None = None, tool: str | None = None
    ) -> None:
        row = {"code": code}
        if root is not None:
            row["project_root"] = str(root)
        if tool is not None:
            row["tool"] = tool
        try:
            secondary = report_failure(
                None,
                FailureRecord("WARNING", code, "shared MCP catalog warning"),
                component="SHARED_MCP_CATALOG",
                operation="frontier_discovery",
            )[1]
        except FutureCancelledError:
            raise
        except Exception:
            secondary = "technical diagnostic emission failed"
        if secondary:
            row["diagnostic_error"] = secondary
        self.warnings.append(row)


def native_tools(gateway: Any) -> list[dict[str, Any]]:
    """Read the native, initialized frontier without reconstructing a Tool."""
    if not gateway.ready:
        raise RuntimeError("Project Gateway is unavailable")
    blocked = getattr(gateway, "tool_blacklist", frozenset())
    return [tool for tool in gateway.tools if tool.get("name") not in blocked]


def _has_marker(root: Path, frontier: SharedToolFrontier) -> bool:
    try:
        with os.scandir(root) as nested:
            for index, entry in enumerate(nested):
                if index >= MAX_PROJECT_CANDIDATES:
                    frontier.warning("PROJECT_MARKER_SCAN_BOUND_REACHED")
                    break
                if is_native_control_name(entry.name):
                    return True
    except OSError:
        frontier.warning("PROJECT_CANDIDATE_UNAVAILABLE")
    return False


def _candidate_paths(
    config: HostRuntimeConfig, frontier: SharedToolFrontier
) -> list[Path]:
    if getattr(config, "single_project", False):
        return [config.projects_root]
    entries: list[Path] = []
    try:
        with os.scandir(config.projects_root) as children:
            visited = 0
            for child in children:
                try:
                    is_symlink = child.is_symlink()
                    is_directory = child.is_dir(follow_symlinks=False)
                except OSError:
                    frontier.warning("PROJECT_CANDIDATE_UNAVAILABLE")
                    continue
                if is_symlink or not is_directory:
                    continue
                if visited >= MAX_PROJECT_CANDIDATES:
                    frontier.warning("PROJECT_CATALOG_SCAN_BOUND_REACHED")
                    break
                visited += 1
                root = Path(child.path)
                if _has_marker(root, frontier):
                    entries.append(root)
    except OSError:
        frontier.warning("PROJECT_CATALOG_READ_FAILED")
    return sorted(entries)


def _add_project(
    frontier: SharedToolFrontier, selection: Any, tools: list[dict[str, Any]]
) -> None:
    contracts: dict[str, str] = {}
    for native in tools:
        try:
            candidate = public_tool(native)
            digest = contract_digest(native)
        except TypeError, ValueError:
            frontier.warning(
                "PROJECT_TOOL_CONTRACT_INVALID", selection.root, native["name"]
            )
            continue
        contracts[native["name"]] = digest
        existing = frontier.tools.get(native["name"])
        if existing is None:
            frontier.tools[native["name"]] = ToolContract(candidate, digest)
        elif existing.digest != digest:
            frontier.quarantined.add(native["name"])
            frontier.warning(
                "PROJECT_TOOL_CONTRACT_CONFLICT",
                selection.root,
                native["name"],
            )
            for root, contracts in frontier.project_contracts.items():
                if native["name"] in contracts:
                    frontier.warning(
                        "PROJECT_TOOL_CONTRACT_CONFLICT",
                        Path(root),
                        native["name"],
                    )
    frontier.project_contracts[str(selection.root)] = contracts


async def _discover_project(
    config: HostRuntimeConfig,
    root: Path,
    gateway_factory: Callable[..., Any],
    frontier: SharedToolFrontier,
    selector=None,
) -> None:
    gateway = None
    selection = None
    try:
        if selector is None:
            selection = await asyncio.to_thread(
                resolve_host_project, config, root
            )
        else:
            selection = await asyncio.to_thread(
                resolve_host_project, config, root, selector=selector
            )
        if (
            not getattr(config, "single_project", False)
            and selection.root.parent != config.projects_root
        ):
            raise ValueError("Project root is not a direct host child")
        gateway = gateway_factory(selection.root, selection=selection)
        await gateway.initialize()
        _add_project(frontier, selection, native_tools(gateway))
    except asyncio.CancelledError, FutureCancelledError:
        raise
    except ToolProtocolError:
        raise
    except OSError, RuntimeError, TypeError, ValueError, KeyError:
        frontier.warning(
            "PROJECT_CANDIDATE_INVALID", selection.root if selection else None
        )
    finally:
        if gateway is not None:
            try:
                await gateway.close()
                with suppress(Exception):
                    process = getattr(gateway, "_process", None)
                    pid = getattr(process, "pid", None)
                    if isinstance(pid, int):
                        os.write(
                            2,
                            (
                                "C117_DISCOVERY_SETTLED "
                                + json.dumps(
                                    {
                                        "broker_pid": os.getpid(),
                                        "owner_pid": pid,
                                    }
                                )
                                + "\n"
                            ).encode(),
                        )
            except asyncio.CancelledError, FutureCancelledError:
                raise
            except OSError, RuntimeError, TypeError, ValueError, KeyError:
                frontier.warning(
                    "PROJECT_CANDIDATE_CLOSE_FAILED",
                    selection.root if selection else None,
                )


async def discover_frontier(
    config: HostRuntimeConfig,
    gateway_factory: Callable[..., Any],
    *,
    selector=None,
) -> SharedToolFrontier:
    "Eagerly union direct child Projects; discovery children never stay warm."
    frontier = SharedToolFrontier()
    try:
        roots = _candidate_paths(config, frontier)
    except asyncio.CancelledError, FutureCancelledError:
        raise
    except OSError, RuntimeError, TypeError, ValueError:
        frontier.warning("PROJECT_CATALOG_READ_FAILED")
        roots = []
    for root in roots:
        await _discover_project(
            config, root, gateway_factory, frontier, selector
        )
    for name in frontier.quarantined:
        frontier.tools.pop(name, None)
    return frontier


__all__ = [
    "SharedToolFrontier",
    "ToolContract",
    "contract_digest",
    "discover_frontier",
    "native_tools",
    "public_tool",
]
