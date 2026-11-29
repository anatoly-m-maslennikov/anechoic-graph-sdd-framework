"""Docker and loopback-MCP backend for the bounded Project MCP launcher."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import re
import time
from typing import Any, Mapping
from urllib.parse import urlsplit

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.mcp_paths import (
    HEALTH_PATH,
    MCP_PATH,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.project_mcp_docker_command import (
    BackendError,
    _bounded_run,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
    runtime_log_level \
    import direct_log_level  # fmt: skip
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
    runtime_images_common \
    import ImageError  # fmt: skip


_DIRECTORY = Path(__file__).resolve().parent
_COMPOSE = _DIRECTORY / "project-mcp.compose.yaml"
_CONTAINER_ID = re.compile(r"[0-9a-f]{12,64}\Z")
_DOCKER_CLIENT_ENV = (
    "HOME",
    "DOCKER_HOST",
    "DOCKER_CONTEXT",
    "DOCKER_CONFIG",
    "XDG_RUNTIME_DIR",
    "TMPDIR",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "ALL_PROXY",
    "NO_PROXY",
    "http_proxy",
    "https_proxy",
    "all_proxy",
    "no_proxy",
)
_PROJECTED_INSPECT_KEYS = frozenset(
    {
        "Id",
        "Image",
        "Config",
        "State",
        "NetworkSettings",
        "Mounts",
    }
)
_INSPECT_FORMAT = (
    '{"Id":{{json .Id}},"Image":{{json .Image}},'
    '"Config":{"Labels":{{json .Config.Labels}}},'
    '"State":{{json .State}},'
    '"NetworkSettings":{"Ports":{{json .NetworkSettings.Ports}}},'
    '"Mounts":{{json .Mounts}}}'
)


def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate Docker inspect member")
        value[key] = item
    return value


class ProjectMcpBackend:
    """Default seam: build/inspect/start one HTTP MCP service, never a worker."""

    def __init__(
        self,
        *,
        build_if_missing: bool = True,
        build_timeout: float = 600.0,
        settings=None,
    ) -> None:
        self.build_if_missing = build_if_missing
        self.build_timeout = build_timeout
        self.settings = settings

    @staticmethod
    def _native_package(source_root, project_root, control_root=None):
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.\
            FEATURE_MCP__shared \
            import select_runtime_project  # fmt: skip
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
            start_mcp \
            import _installed_source_root  # fmt: skip

        try:
            selection = select_runtime_project(project_root, control_root)
            if Path(source_root) != _installed_source_root(selection.root):
                raise ValueError(
                    "native Project requires its installed runtime package"
                )
            return selection
        except Exception as error:
            raise ImageError("IMAGE_INPUT_UNAVAILABLE") from error

    def _check_native_selection(self, selection):
        native = getattr(self, "_native_selection", None)
        if native is not None and (
            selection != native
            or self._native_package(
                self._native_source, native.root, native.control_relative
            )
            != native
        ):
            raise BackendError("IMAGE_INPUT_UNAVAILABLE")

    def resolve_image(
        self, source_root, explicit_id, *, project_root, selection=None
    ):
        self._image_evidence = None
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.\
            FEATURE_MCP__shared \
            import ProjectBinding  # fmt: skip
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
            docker__shared \
            import ImageManager  # fmt: skip

        if selection is not None and not isinstance(selection, ProjectBinding):
            raise ImageError("IMAGE_INPUT_UNAVAILABLE")
        control = selection.control_relative if selection is not None else None
        self._native_selection = self._native_package(
            source_root, project_root, control
        )
        if selection is not None and self._native_selection != selection:
            raise ImageError("IMAGE_INPUT_UNAVAILABLE")
        self._native_source = source_root
        options = {}
        if self.settings is not None and self.settings.docker_context:
            from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
                image_docker_client \
                import bounded_run  # fmt: skip

            def executor(argv, **kwargs):
                env = kwargs.get("env", {})
                return bounded_run(
                    [
                        argv[0],
                        "--context",
                        self.settings.docker_context,
                        *argv[1:],
                    ],
                    cwd=kwargs["cwd"],
                    timeout=kwargs["timeout"],
                    capture_stdout=argv[1] != "build",
                    buildx_config=env.get("BUILDX_CONFIG"),
                )

            options["executor"] = executor
        manager = ImageManager(
            source_root,
            timeout=self.build_timeout,
            project_root=project_root,
            **options,
        )
        image_id = manager.resolve(
            explicit_id=explicit_id,
            build_if_missing=self.build_if_missing,
            use_packaged_assets=True,
        )
        packaged = True
        identity = manager.identity(use_packaged_assets=packaged)
        manager._inspect(image_id, identity)
        manager._current(identity, use_packaged_assets=packaged)
        self._image_evidence = (manager, identity, image_id, packaged)
        return image_id, identity.fingerprint

    @staticmethod
    def _safe_instance(selection: object) -> str:
        value = getattr(selection, "instance_id", None)
        if not isinstance(value, str) or not re.fullmatch(
            r"[0-9a-f]{64}", value
        ):
            raise BackendError()
        return value

    @staticmethod
    def _root(selection: object) -> Path:
        try:
            root = Path(getattr(selection, "root"))
        except (TypeError, ValueError) as error:
            raise BackendError() from error
        if not root.is_absolute() or root.is_symlink() or not root.is_dir():
            raise BackendError()
        return root

    @staticmethod
    def _control(selection: object) -> str:
        value = getattr(selection, "control_relative", None)
        if (
            not isinstance(value, Path)
            or value.is_absolute()
            or len(value.parts) != 1
        ):
            raise BackendError()
        return value.as_posix()

    @staticmethod
    def _compose_project(selection: object) -> str:
        value = getattr(selection, "compose_project", None)
        if not isinstance(value, str) or not re.fullmatch(
            r"anechoic-mcp-[0-9a-f]{24}", value
        ):
            raise BackendError()
        return value

    @staticmethod
    def _environment(
        selection: object, image_id: str, fingerprint: str, port: int
    ) -> dict[str, str]:
        root = ProjectMcpBackend._root(selection)
        if not isinstance(image_id, str) or not re.fullmatch(
            r"sha256:[0-9a-f]{64}", image_id
        ):
            raise BackendError()
        if not isinstance(fingerprint, str) or not re.fullmatch(
            r"[0-9a-f]{64}", fingerprint
        ):
            raise BackendError()
        if (
            isinstance(port, bool)
            or not isinstance(port, int)
            or not 1 <= port <= 65535
        ):
            raise BackendError()
        environment = {
            "PATH": os.environ.get("PATH", ""),
            "ANECHOIC_IMAGE": image_id,
            "ANECHOIC_PROJECT_ROOT": str(root),
            "ANECHOIC_CONTROL_ROOT": ProjectMcpBackend._control(selection),
            "ANECHOIC_PROJECT_INSTANCE_ID": ProjectMcpBackend._safe_instance(
                selection
            ),
            "ANECHOIC_RUNTIME_FINGERPRINT": fingerprint,
            "ANECHOIC_MCP_HTTP_PORT": str(port),
            "ANECHOIC_LOG_LEVEL": direct_log_level(),
        }
        for name in _DOCKER_CLIENT_ENV:
            if name in os.environ:
                environment[name] = os.environ[name]
        return environment

    @staticmethod
    def _docker_client_environment(context=None) -> dict[str, str]:
        """Pass Docker client context without ambient service credentials."""
        environment = {"PATH": os.environ.get("PATH", "")}
        for name in _DOCKER_CLIENT_ENV:
            if name in os.environ:
                environment[name] = os.environ[name]
        if context is not None:
            environment.pop("DOCKER_HOST", None)
            environment["DOCKER_CONTEXT"] = context
        return environment

    @staticmethod
    def _projection_matches_selection(
        row: Mapping[str, Any], selection: object
    ) -> bool:
        """Require the narrow inspect projection to bind exactly one Project mount."""
        if set(row) != _PROJECTED_INSPECT_KEYS:
            return False
        config = row.get("Config")
        labels = config.get("Labels") if isinstance(config, Mapping) else None
        root = ProjectMcpBackend._root(selection)
        if not isinstance(labels, Mapping) or (
            labels.get("org.anechoic.project")
            != ProjectMcpBackend._safe_instance(selection)
            or labels.get("org.anechoic.service") != "mcp-http"
            or labels.get("org.anechoic.control_root")
            != ProjectMcpBackend._control(selection)
            or labels.get("org.anechoic.host_project_root") != str(root)
        ):
            return False
        mounts = row.get("Mounts")
        if (
            not isinstance(mounts, list)
            or len(mounts) != 2
            or not all(isinstance(m, Mapping) for m in mounts)
        ):
            return False
        volume = [
            m
            for m in mounts
            if m.get("Type") == "volume"
            and m.get("Name") == "anechoic-framework-db"
            and m.get("Destination") == "/var/lib/anechoic"
            and m.get("RW") is True
        ]
        if len(volume) != 1:
            return False
        mount = next(m for m in mounts if m is not volume[0])
        source = mount.get("Source")
        return (
            mount.get("Type") == "bind"
            and mount.get("Destination") == "/project"
            and isinstance(source, str)
            and Path(source) == root
        )

    def inspect(self, selection, *, timeout: float = 30.0):
        """Read the selected Project's Docker namespace within one deadline."""
        self._check_native_selection(selection)
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not 0 < timeout <= 30.0
        ):
            raise BackendError("DOCKER_PUBLICATION_FAILED")
        deadline = time.monotonic() + float(timeout)

        def remaining() -> float:
            value = deadline - time.monotonic()
            if value <= 0:
                raise BackendError("DOCKER_PUBLICATION_FAILED")
            return value

        instance = self._safe_instance(selection)
        listing = _bounded_run(
            [
                "docker",
                "ps",
                "--all",
                "--filter",
                f"label=org.anechoic.project={instance}",
                "--filter",
                "label=org.anechoic.service=mcp-http",
                "--format",
                "{{.ID}}",
            ],
            timeout=remaining(),
            env=self._docker_client_environment(
                self.settings.docker_context
                if self.settings is not None
                else None
            ),
        )
        identifiers = [
            line.strip() for line in listing.splitlines() if line.strip()
        ]
        if len(identifiers) > 1 or any(
            _CONTAINER_ID.fullmatch(value) is None for value in identifiers
        ):
            raise BackendError("DOCKER_PUBLICATION_FAILED")
        rows: list[dict[str, Any]] = []
        for identifier in identifiers:
            raw = _bounded_run(
                [
                    "docker",
                    "container",
                    "inspect",
                    "--format",
                    _INSPECT_FORMAT,
                    identifier,
                ],
                timeout=remaining(),
                env=self._docker_client_environment(
                    self.settings.docker_context
                    if self.settings is not None
                    else None
                ),
            )
            try:
                value = json.loads(raw, object_pairs_hook=_unique_object)
                if not isinstance(
                    value, dict
                ) or not self._projection_matches_selection(value, selection):
                    raise ValueError()
                rows.append(value)
            except (TypeError, ValueError, json.JSONDecodeError) as error:
                raise BackendError("RUNTIME_MISMATCH") from error
        return rows

    def collect_legacy_processes(
        self, admission: object, deadline: float
    ) -> Mapping[str, object]:
        """Query the actual Docker namespace without acting on any container.

        The generic migration collector validates a complete sealed process
        identity before it can classify a non-empty roster as ``observed``.
        Docker's existing inspect projection does not carry that identity, so
        a live row is deliberately returned as raw provider evidence and the
        caller will block rather than guess that it belongs to the predecessor.
        """
        selection = getattr(admission, "selection", None)
        root = getattr(admission, "project_root", None)
        instance = getattr(admission, "project_instance_id", None)
        if (
            selection is None
            or getattr(selection, "root", None) != root
            or getattr(selection, "instance_id", None) != instance
        ):
            return {"outcome": "unavailable", "records": []}
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return {"outcome": "unavailable", "records": []}
        rows = self.inspect(selection, timeout=min(30.0, remaining))
        records: list[dict[str, object]] = []
        for row in rows:
            if not isinstance(row, Mapping):
                return {"outcome": "unavailable", "records": []}
            config = row.get("Config")
            labels = (
                config.get("Labels") if isinstance(config, Mapping) else None
            )
            records.append(
                {
                    "container_id": row.get("Id"),
                    "labels": dict(labels)
                    if isinstance(labels, Mapping)
                    else None,
                }
            )
        return {"outcome": "complete", "records": records}

    @staticmethod
    def _compose_file(value: Path | str) -> Path:
        """Admit one regular, absolute Compose carrier before invoking Docker."""
        try:
            compose = Path(value)
            if (
                not compose.is_absolute()
                or compose.is_symlink()
                or not compose.is_file()
            ):
                raise BackendError()
            return compose
        except BackendError:
            raise
        except (OSError, TypeError, ValueError) as error:
            raise BackendError() from error

    def _start(
        self,
        selection,
        image_id,
        fingerprint,
        compose_file: Path | str,
        timeout,
        port,
    ):
        if (
            not isinstance(timeout, (int, float))
            or isinstance(timeout, bool)
            or timeout <= 0
        ):
            raise BackendError()
        compose = self._compose_file(compose_file)
        command = [
            "docker",
            "compose",
            "--env-file",
            "/dev/null",
            "--project-name",
            self._compose_project(selection),
            "-f",
            str(compose),
            "up",
            "-d",
            "--wait",
            "--wait-timeout",
            str(max(1, int(timeout))),
            "--no-recreate",
            "--no-deps",
            "mcp-http",
        ]
        environment = self._environment(selection, image_id, fingerprint, port)
        if self.settings is not None:
            if self.settings.docker_context is not None:
                environment.pop("DOCKER_HOST", None)
                environment["DOCKER_CONTEXT"] = self.settings.docker_context
            environment["ANECHOIC_LOG_LEVEL"] = self.settings.log_level
            environment["ANECHOIC_WORKBENCH_STORAGE"] = (
                self.settings.workbench_storage
            )
            environment["ANECHOIC_JOURNAL_STORAGE"] = (
                self.settings.journal_storage
            )
        _bounded_run(command, timeout=float(timeout), env=environment)

    def start(self, selection, image_id, fingerprint, timeout, port):
        """Start development mode from its checked-in Compose carrier."""
        self._check_native_selection(selection)
        try:
            manager, identity, resolved_id, packaged = self._image_evidence
        except AttributeError, TypeError:
            raise BackendError("IMAGE_INPUT_UNAVAILABLE") from None
        if (image_id, fingerprint) != (resolved_id, identity.fingerprint):
            raise BackendError("IMAGE_INPUT_UNAVAILABLE")
        manager._current(identity, use_packaged_assets=packaged)
        self._start(selection, image_id, fingerprint, _COMPOSE, timeout, port)

    @staticmethod
    async def _initialize(url: str, timeout: float) -> None:
        import httpx2
        from mcp.client.session import ClientSession
        from mcp.client.streamable_http import streamable_http_client

        async with httpx2.AsyncClient(
            trust_env=False, follow_redirects=False, timeout=timeout
        ) as client:
            response = await client.get(
                url.removesuffix(MCP_PATH) + HEALTH_PATH
            )
            if (
                response.status_code != 200
                or response.json().get("state") != "ready"
            ):
                raise ValueError("Project is not ready")
            async with (
                streamable_http_client(url, http_client=client) as streams,
                ClientSession(*streams) as session,
            ):
                await session.initialize()

    def health(self, full_mcp_url, timeout):
        try:
            address = urlsplit(full_mcp_url)
            valid = (
                address.scheme == "http"
                and address.hostname == "127.0.0.1"
                and address.port is not None
                and 1 <= address.port <= 65535
                and address.path == MCP_PATH
                and not address.query
                and not address.fragment
                and address.username is None
                and address.password is None
                and address.netloc == f"127.0.0.1:{address.port}"
            )
        except TypeError, ValueError:
            valid = False
        if (
            not valid
            or isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or timeout <= 0
        ):
            return False
        try:
            asyncio.run(
                asyncio.wait_for(
                    self._initialize(full_mcp_url, float(timeout)),
                    timeout=float(timeout),
                )
            )
        except Exception:
            return False
        return True


def collect_legacy_processes(
    admission: object, deadline: float
) -> Mapping[str, object]:
    """Provider hook used only by retained-migration read-only collection."""
    return ProjectMcpBackend(build_if_missing=False).collect_legacy_processes(
        admission, deadline
    )


__all__ = ["BackendError", "ProjectMcpBackend", "collect_legacy_processes"]
