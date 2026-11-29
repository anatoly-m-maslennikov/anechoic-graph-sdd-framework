"""Explicit Project-scoped Docker lifecycle; never creates Workflow requests."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

try:
    from .image_reference import IMMUTABLE_IMAGE, image_reference
    from .mcp_paths import MCP_PATH
except ImportError:
    from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image_reference import (
        IMMUTABLE_IMAGE,
        image_reference,
    )
    from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.mcp_paths \
        import MCP_PATH  # fmt: skip

DIRECTORY = Path(__file__).resolve().parent
SOURCE_ROOT = DIRECTORY.parents[3]
_DIAGNOSTIC_LIMIT = 4096


def _startup_diagnostic(value: object) -> str:
    """Redact recognizable credentials before bounding startup diagnostics."""
    if not isinstance(value, str):
        return ""
    value = re.sub(
        r"(?im)\b(?:bearer\s+|(?:(?:access[_-]?|refresh[_-]?|id[_-]?|api[_-]?)?token"
        r"|(?:client[_-]?)?secret|password|credentials?|api[_-]?key|authorization)[\"']?\s*[=:]).*$",
        "[redacted]",
        value,
    )
    value = re.sub(
        r"(?i)\b([a-z][a-z0-9+.-]*://)[^/\s@]+@", r"\1[redacted]@", value
    )
    return value[-_DIAGNOSTIC_LIMIT:]


class Runtime:
    def __init__(self, root, *, image=None):
        self.root = Path(root).resolve(strict=True)
        if image is not None and (
            not isinstance(image, str)
            or IMMUTABLE_IMAGE.fullmatch(image) is None
        ):
            raise ValueError(
                "Runtime image must be an immutable sha256 image ID"
            )
        self.image = image
        self.project = (
            "anechoic-"
            + hashlib.sha256(str(self.root).encode()).hexdigest()[:12]
        )

    def environment(self):
        environment = dict(
            os.environ,
            ANECHOIC_PROJECT_ROOT=str(self.root),
            ANECHOIC_IMAGE=self.image or image_reference(os.environ),
        )
        return environment

    def command(self, *arguments, http=False):
        command = [
            "docker",
            "compose",
            "--env-file",
            "/dev/null",
            "--project-name",
            self.project,
            "-f",
            str(DIRECTORY / "compose.yaml"),
        ]
        if http:
            command += ["-f", str(DIRECTORY / "mcp-http.compose.yaml")]
        return command + list(arguments)

    def call(self, *arguments, http=False, capture=True, timeout=60):
        result = subprocess.run(
            self.command(*arguments, http=http),
            env=self.environment(),
            text=True,
            capture_output=capture,
            timeout=timeout,
            check=False,
        )
        if result.returncode:
            raise RuntimeError("Docker operation failed; inspect service logs")
        return result.stdout if capture else None

    def _project_temp_root(self, *, create=False):
        path = self.root / ".anechoic_tmp"
        if path.is_symlink():
            raise ValueError("Runtime temporary root must not be a symlink")
        try:
            if create:
                path.mkdir(exist_ok=True)
            resolved = path.resolve(strict=True)
        except OSError as error:
            raise ValueError(
                "Runtime temporary root is unavailable"
            ) from error
        if not path.is_dir() or resolved != path:
            raise ValueError(
                "Runtime temporary root must be a project directory"
            )
        return path

    def _image_manager(self, *, create_temp=False, timeout=600):
        try:
            from .docker__shared import ImageManager
        except ImportError:
            from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
                docker__shared \
                import ImageManager  # fmt: skip
        return ImageManager(
            SOURCE_ROOT,
            project_root=self.root,
            timeout=timeout,
            build_temp_root=self._project_temp_root(create=create_temp),
        )

    def _ensure_launch_image(self):
        if self.image is not None:
            return self.image
        if os.environ.get("ANECHOIC_IMAGE"):
            self.image = image_reference(os.environ)
            return self.image
        self.image = self._image_manager().resolve(build_if_missing=False)
        return self.image

    def build(self, *, use_packaged_assets=False, timeout=600):
        self.image = self._image_manager(
            create_temp=True, timeout=timeout
        ).resolve(use_packaged_assets=use_packaged_assets)
        return self.image

    def prepare(self):
        for relative in (".anechoic_anechoic", "_anechoic_anechoic", ".git"):
            if (self.root / relative).is_symlink():
                raise ValueError("Runtime mounts must not be symlinks")
        if (
            not any(
                (self.root / name).is_dir()
                for name in (".anechoic_anechoic", "_anechoic_anechoic")
            )
            or not (self.root / ".git").is_dir()
        ):
            raise ValueError(
                "Project authority and a directory Git repository are required"
            )
        for relative in (".anechoic_install", ".anechoic_tmp", "tmp"):
            path = self.root / relative
            if path.is_symlink():
                raise ValueError("Runtime mounts must not be symlinks")
            path.mkdir(exist_ok=True)

    def status(self):
        raw = self.call("ps", "--all", "--format", "json")
        services = [
            json.loads(line) for line in raw.splitlines() if line.strip()
        ]
        return {
            "runtime": "docker",
            "project_name": self.project,
            "services": services,
        }

    def _http_port(self):
        value = os.environ.get("ANECHOIC_MCP_HTTP_PORT", "")
        try:
            port = int(value)
        except ValueError as error:
            raise ValueError(
                "Set ANECHOIC_MCP_HTTP_PORT to an integer in 1..65535"
            ) from error
        if not 1 <= port <= 65535:
            raise ValueError(
                "Set ANECHOIC_MCP_HTTP_PORT to an integer in 1..65535"
            )
        return port

    @staticmethod
    def _http_publisher_admitted(status, port):
        """Require the exact host binding before advertising an HTTP endpoint."""
        services = status.get("services") if isinstance(status, dict) else None
        if not isinstance(services, list):
            return False
        rows = [
            row
            for row in services
            if isinstance(row, dict) and row.get("Service") == "mcp-http"
        ]
        if len(rows) != 1:
            return False
        row = rows[0]
        if row.get("State") != "running" or row.get("Health") != "healthy":
            return False
        publishers = row.get("Publishers")
        if not isinstance(publishers, list) or len(publishers) != 1:
            return False
        publisher = publishers[0]
        return (
            isinstance(publisher, dict)
            and publisher.get("Protocol") == "tcp"
            and publisher.get("TargetPort") == 8092
            and publisher.get("PublishedPort") == port
            and publisher.get("URL") == "127.0.0.1"
        )

    def mcp_http_start(self):
        self.prepare()
        port = self._http_port()
        self._ensure_launch_image()
        self.call(
            "up",
            "-d",
            "--wait",
            "--wait-timeout",
            "420",
            "--force-recreate",
            "mcp-http",
            http=True,
            timeout=450,
        )
        if not self._http_publisher_admitted(self.mcp_http_status(), port):
            raise RuntimeError("HTTP MCP published listener admission failed")
        return {
            "runtime": "docker",
            "service": "mcp-http",
            "outcome": "ready",
            "url": f"http://127.0.0.1:{port}{MCP_PATH}",
        }

    def mcp_http_stop(self):
        self.call("stop", "mcp-http", http=True, timeout=60)
        return {
            "runtime": "docker",
            "service": "mcp-http",
            "outcome": "stopped",
        }

    def mcp_http_status(self):
        raw = self.call("ps", "--all", "--format", "json", http=True)
        services = [
            json.loads(line) for line in raw.splitlines() if line.strip()
        ]
        result = {
            "runtime": "docker",
            "service": "mcp-http",
            "project_name": self.project,
            "services": services,
        }
        try:
            result["url"] = f"http://127.0.0.1:{self._http_port()}{MCP_PATH}"
        except ValueError:
            result["url"] = None
        return result


def _project_mcp_port(value):
    try:
        port = int(value)
    except (TypeError, ValueError) as error:
        raise argparse.ArgumentTypeError(
            "--port must be an integer in 1..65535"
        ) from error
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError(
            "--port must be an integer in 1..65535"
        )
    return port


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=SOURCE_ROOT)
    parser.add_argument("--image", help=argparse.SUPPRESS)
    parser.add_argument(
        "--control-root",
        help="Direct _anechoic_<project> or legacy .anechoic_<project> folder, when explicit selection is needed",
    )
    parser.add_argument(
        "--source-root",
        type=Path,
        help="Explicit Framework checkout with image build inputs; required for project-mcp",
    )
    parser.add_argument(
        "--startup-timeout",
        type=float,
        default=420,
        help="Bound startup/readiness seconds (maximum 420)",
    )
    parser.add_argument(
        "--build-timeout",
        type=float,
        default=600,
        help="Bound image build seconds (maximum 600)",
    )
    parser.add_argument(
        "--no-build",
        action="store_true",
        help="Refuse a missing compatible image instead of building",
    )
    parser.add_argument(
        "--image-mode",
        choices=("refresh", "existing"),
        help="Asset selection for build (default: refresh)",
    )
    parser.add_argument(
        "--port",
        type=_project_mcp_port,
        help="Assert the Project Settings HTTP port for project-mcp (1..65535)",
    )
    parser.add_argument(
        "--output",
        choices=["json", "url"],
        default="json",
        help="Project MCP result format",
    )
    parser.add_argument(
        "operation",
        choices=[
            "build",
            "status",
            "logs",
            "mcp",
            "mcp-http-start",
            "mcp-http-stop",
            "mcp-http-status",
            "project-mcp",
        ],
    )
    return parser


def main():
    parser = _parser()
    args = parser.parse_args()
    if args.image_mode is not None and args.operation != "build":
        parser.error("--image-mode applies to build only")
    if args.operation == "project-mcp":
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
            project_mcp_launcher \
            import Launcher  # fmt: skip

        result = Launcher().launch(
            args.project_root,
            None,
            control_root=args.control_root,
            image=args.image,
            source_root=args.source_root,
            timeout=args.startup_timeout,
            port=args.port,
            build_if_missing=not args.no_build,
            build_timeout=args.build_timeout,
        )
        ready = (
            result.get("disposition") in ("started", "reused")
            and result.get("readiness") is True
        )
        print(
            result["url"]
            if args.output == "url" and ready
            else json.dumps(result, sort_keys=True)
        )
        return 0 if ready else 1
    runtime = Runtime(args.project_root, image=args.image)
    if args.operation == "build":
        if not 0 < args.build_timeout <= 600:
            parser.error("--build-timeout must be within (0, 600]")
        print(
            runtime.build(
                use_packaged_assets=args.image_mode == "existing",
                timeout=args.build_timeout,
            )
        )
    elif args.operation == "status":
        print(json.dumps(runtime.status()))
    elif args.operation == "logs":
        runtime.call("logs", "--tail", "100", capture=False)
    elif args.operation == "mcp-http-start":
        print(json.dumps(runtime.mcp_http_start()))
    elif args.operation == "mcp-http-stop":
        print(json.dumps(runtime.mcp_http_stop()))
    elif args.operation == "mcp-http-status":
        print(json.dumps(runtime.mcp_http_status()))
    else:
        runtime.prepare()
        runtime._ensure_launch_image()
        os.execvpe(
            "docker",
            runtime.command("run", "--rm", "--no-deps", "-T", "mcp"),
            runtime.environment(),
        )


if __name__ == "__main__":
    raise SystemExit(main())
