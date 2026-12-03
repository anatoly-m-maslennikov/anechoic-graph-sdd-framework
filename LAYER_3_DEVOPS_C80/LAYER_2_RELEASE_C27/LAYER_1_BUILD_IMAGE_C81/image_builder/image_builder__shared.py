"""Build and admit immutable images from a verified Release package."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import subprocess
import tempfile

from ._release_image_build import (
    ImageBuild,
    _IMAGE,
    _PRUNE_BUILD_CACHE,
    _remove_finder_metadata as _remove_finder_metadata,
)
from ._release_image_receipt import (
    _receipt_path as _receipt_path,
    ready_predecessor as ready_predecessor,
)
from ..image_identity.image_identity__shared import (
    ENGINE as ENGINE,
    DOCKERFILE as DOCKERFILE,
    DOCKERIGNORE as DOCKERIGNORE,
    RETIRED_ASSETS as RETIRED_ASSETS,
    TOOL_REGISTRY as TOOL_REGISTRY,
    _EXCLUDED as _EXCLUDED,
    _SECRETS as _SECRETS,
    _REQUIRED as _REQUIRED,
    _excluded as _excluded,
    ImageIdentity,
    ImageInputIdentity,
)
from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)


_SHA = re.compile(r"[0-9a-f]{64}\Z")
_SCHEMA = "org.anechoic.runtime.schema"
_FINGERPRINT = "org.anechoic.runtime.fingerprint"
_STACK = "org.anechoic.runtime.stack"
_VERSION = "org.opencontainers.image.version"


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


class ImageManager(ImageBuild, ImageInputIdentity):
    def __init__(
        self,
        source_root: Path,
        *,
        project_root: Path,
        build_temp_root: Path | None = None,
        build_provenance: dict[str, str] | None = None,
        timeout: float | None = None,
        executor=None,
        source_provider=None,
        private_builder=None,
    ):
        self.private_builder = (
            dict(private_builder)
            if isinstance(private_builder, dict)
            else private_builder
        )
        if private_builder is not None:
            self._validate_private_builder_shape()
        self.source_provider = source_provider
        self._source_map = {}
        self.source_root = Path(source_root)
        self.project_root = Path(project_root)
        self.build_temp_root = (
            Path(build_temp_root) if build_temp_root is not None else None
        )
        if timeout is None:
            timeout = runtime_timeout(
                "build", mounted_folder=self.project_root
            )
        self.timeout = timeout
        self.executor = executor
        self.uid, self.gid = os.getuid(), os.getgid()
        machine = {"aarch64": "arm64", "x86_64": "amd64"}.get(
            platform.machine().lower(), platform.machine().lower()
        )
        if machine not in {
            "amd64",
            "arm64",
            "arm",
            "386",
            "ppc64le",
            "s390x",
            "riscv64",
        }:
            raise ValueError("unsupported image platform")
        self.platform = "linux/" + machine
        if timeout is not None and (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not 0 < timeout <= 900
        ):
            raise ValueError("invalid image timeout")
        self.labels = {}
        self._set_provenance(build_provenance)

    def _set_provenance(self, build_provenance):
        if build_provenance is not None:
            if not isinstance(build_provenance, dict) or set(
                build_provenance
            ) != {
                "project_id",
                "project_root",
                "control_root",
                "project_name",
                "head_commit",
            }:
                raise ValueError("invalid image provenance")
            p = build_provenance
            if (
                not all(
                    isinstance(v, str) and v and "\x00" not in v
                    for v in p.values()
                )
                or _SHA.fullmatch(p["project_id"]) is None
                or re.fullmatch(
                    r"(?:[0-9a-f]{40}|[0-9a-f]{64})", p["head_commit"]
                )
                is None
                or not p["project_name"].strip()
                or Path(p["project_root"]) != self.project_root
                or not PurePosixPath(p["project_root"]).is_absolute()
                or ".." in PurePosixPath(p["project_root"]).parts
                or len(PurePosixPath(p["control_root"]).parts) != 1
                or not p["control_root"].startswith(
                    (".anechoic_", "_anechoic_")
                )
                or len(p["control_root"]) <= len(".anechoic_")
            ):
                raise ValueError("invalid image provenance")
            self.labels = {
                "org.anechoic.project": p["project_id"],
                "org.anechoic.host_project_root": p["project_root"],
                "org.anechoic.control_root": p["control_root"],
                "org.anechoic.project.name": p["project_name"],
                "org.anechoic.source.head_commit": p["head_commit"],
            }

    def _validate_private_builder_shape(self):
        binding = self.private_builder
        keys = {
            "name",
            "node",
            "endpoint",
            "container_id",
            "daemon_id",
            "buildx_config",
            "registry_sha256",
            "docker_config",
            "owner_label",
            "image_id",
            "started_at",
        }
        if (
            not isinstance(binding, dict)
            or set(binding) != keys
            or any(
                not isinstance(value, str) or not value
                for value in binding.values()
            )
        ):
            raise ValueError("invalid private builder identity")
        if any(
            re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", binding[key])
            is None
            for key in ("name", "node", "endpoint")
        ):
            raise ValueError("invalid private builder identity")
        if (
            re.fullmatch(r"[0-9a-f]{64}", binding["container_id"]) is None
            or re.fullmatch(r"sha256:[0-9a-f]{64}", binding["image_id"])
            is None
            or _SHA.fullmatch(binding["registry_sha256"]) is None
        ):
            raise ValueError("invalid private builder identity")
        docker_config = Path(binding["docker_config"])
        if (
            not docker_config.is_absolute()
            or docker_config.resolve() != docker_config
        ):
            raise ValueError("invalid Docker configuration")
        config = Path(binding["buildx_config"])
        if not config.is_absolute() or config.resolve() != config:
            raise ValueError("invalid private builder configuration")

    def _verify_private_builder(self):
        binding = self.private_builder
        self._validate_private_builder_shape()
        config = Path(binding["buildx_config"])
        registry = config / "instances" / binding["name"]
        if (
            config.is_symlink()
            or not config.is_dir()
            or registry.is_symlink()
            or not registry.is_file()
        ):
            raise RuntimeError("private builder identity unavailable")
        try:
            raw = registry.read_bytes()
            if (
                len(raw) > 65536
                or hashlib.sha256(raw).hexdigest()
                != binding["registry_sha256"]
            ):
                raise ValueError("builder registry changed")
            record = json.loads(raw, object_pairs_hook=_unique)
            nodes = record["Nodes"]
            if (
                record["Name"] != binding["name"]
                or record["Driver"] != "docker-container"
                or len(nodes) != 1
                or nodes[0]["Name"] != binding["node"]
                or nodes[0]["Endpoint"] != binding["endpoint"]
            ):
                raise ValueError("builder registry differs")
            if (
                os.environ.get("DOCKER_CONTEXT") != binding["endpoint"]
                or os.environ.get("DOCKER_CONFIG") != binding["docker_config"]
                or os.environ.get("DOCKER_HOST")
            ):
                raise ValueError("Docker endpoint differs")
            daemon = self._run(
                ("docker", "info", "--format", "{{.ID}}"), buildx=config
            ).strip()
            rows = json.loads(
                self._run(
                    (
                        "docker",
                        "container",
                        "inspect",
                        binding["container_id"],
                    ),
                    buildx=config,
                ),
                object_pairs_hook=_unique,
            )
            if (
                daemon != binding["daemon_id"]
                or len(rows) != 1
                or rows[0]["Id"] != binding["container_id"]
                or rows[0]["Name"] != "/buildx_buildkit_" + binding["node"]
                or rows[0]["Image"] != binding["image_id"]
                or rows[0]["State"]["Running"] is not True
                or rows[0]["State"]["StartedAt"] != binding["started_at"]
                or rows[0]["Config"]["Labels"].get(
                    "org.anechoic.qualification.solve"
                )
                != binding["owner_label"]
            ):
                raise ValueError("builder container differs")
        except (
            OSError,
            AttributeError,
            KeyError,
            TypeError,
            ValueError,
        ) as error:
            raise RuntimeError("private builder identity changed") from error

    def _docker_environment(self, buildx):
        env = {
            key: value
            for key, value in os.environ.items()
            if key
            in {
                "HOME",
                "PATH",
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
            }
        }
        if buildx:
            env["BUILDX_CONFIG"] = str(buildx)
        return env

    def _run(self, args, *, cwd=None, buildx=None, build_progress=False):
        env = self._docker_environment(buildx)
        try:
            with tempfile.TemporaryFile() as output:
                run = self.executor or subprocess.run
                result = run(
                    list(args),
                    cwd=cwd or self.source_root,
                    stdin=subprocess.DEVNULL,
                    stdout=output,
                    stderr=subprocess.STDOUT
                    if build_progress
                    else subprocess.DEVNULL,
                    timeout=self.timeout,
                    check=False,
                    env=env,
                )
                if result.returncode != 0:
                    raise RuntimeError("Docker image operation failed")
                if output.tell() > 4 * 1024 * 1024:
                    if build_progress:
                        return ""
                    raise RuntimeError("Docker image output too large")
                output.seek(0)
                return output.read().decode(
                    "utf-8", errors="replace" if build_progress else "strict"
                )
        except (OSError, UnicodeError, subprocess.SubprocessError) as error:
            raise RuntimeError("Docker image operation unavailable") from error

    def _expected_labels(self, identity: ImageIdentity) -> dict[str, str]:
        return {
            _SCHEMA: "1",
            _FINGERPRINT: identity.fingerprint,
            _VERSION: identity.version,
            **self.labels,
        }

    def _inspect(self, image: str, identity: ImageIdentity):
        try:
            values = json.loads(
                self._run(("docker", "image", "inspect", image)),
                object_pairs_hook=_unique,
            )
            if (
                not isinstance(values, list)
                or len(values) != 1
                or not isinstance(values[0], dict)
            ):
                raise ValueError("invalid image inspection")
            row = values[0]
            labels = row["Config"]["Labels"]
            expected = self._expected_labels(identity)
            if (
                row["Id"] != image
                or row.get("Os") != "linux"
                or row.get("Architecture") != self.platform.split("/")[1]
                or not isinstance(labels, dict)
                or labels.get(_STACK, "current") != identity.stack
                or any(labels.get(k) != v for k, v in expected.items())
            ):
                raise ValueError("image identity differs")
        except (KeyError, TypeError, ValueError) as error:
            raise RuntimeError("image admission failed") from error

    def resolve(
        self,
        explicit_id: str | None = None,
        build_if_missing: bool = True,
        *,
        use_packaged_assets: bool = False,
    ) -> str:
        self.build_timings = {}
        if self.private_builder is not None:
            self._verify_private_builder()
        if (
            type(build_if_missing) is not bool
            or type(use_packaged_assets) is not bool
        ):
            raise ValueError("invalid image selection")
        identity = self.identity(use_packaged_assets=True)
        if explicit_id is not None:
            if (
                not isinstance(explicit_id, str)
                or _IMAGE.fullmatch(explicit_id) is None
            ):
                raise ValueError("invalid immutable image")
            self._inspect(explicit_id, identity)
            if self.identity(use_packaged_assets=True) != identity:
                raise RuntimeError("image inputs changed")
            return explicit_id
        if not build_if_missing or not self.labels:
            raise RuntimeError("image build unavailable")
        return self._build(identity)

    def _tag_images(self, tag: str) -> set[str]:
        raw = self._run(
            ("docker", "image", "ls", "--all", "--quiet", "--no-trunc", tag)
        )
        return {line.strip() for line in raw.splitlines() if line.strip()}

    def _tag(self, image: str, role: str) -> str:
        tag = f"anechoic-runtime:{role}-{image[7:]}"
        ids = self._tag_images(tag)
        if ids and ids != {image}:
            raise RuntimeError("release image tag collision")
        if not ids:
            self._run(("docker", "image", "tag", image, tag))
        if self._tag_images(tag) != {image}:
            raise RuntimeError("release image tag verification failed")
        return tag

    def prune_build_cache(self) -> None:
        if self.private_builder is not None:
            self._verify_private_builder()
            return
        with tempfile.TemporaryDirectory(dir=self.build_temp_root) as buildx:
            self._run(_PRUNE_BUILD_CACHE, buildx=buildx)

    def mark_production_image(self, image: str) -> str:
        if not isinstance(image, str) or _IMAGE.fullmatch(image) is None:
            raise ValueError("invalid immutable image")
        identity = self.identity(use_packaged_assets=True)
        self._inspect(image, identity)
        if self.identity(use_packaged_assets=True) != identity:
            raise RuntimeError("image inputs changed")
        tag = self._tag(image, "prod")
        candidate_tag = f"anechoic-runtime:test-{image[7:]}"
        if self._tag_images(candidate_tag) == {image}:
            self._run(("docker", "image", "rm", candidate_tag))
        return tag
