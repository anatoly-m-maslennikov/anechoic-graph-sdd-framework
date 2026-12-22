"""Exercise C202 health through the real Rust process and Unix socket."""

import http.client
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import uuid


class LocalHttp(http.client.HTTPConnection):
    def __init__(self, path: Path):
        super().__init__("localhost", timeout=3)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


def health(path: Path, token: str, caller: str = "C201", body: str = "{}"):
    conn = LocalHttp(path)
    try:
        conn.request(
            "POST",
            "/health",
            body,
            {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
                "X-ANECHOIC-Component": caller,
            },
        )
        response = conn.getresponse()
        return response.status, json.loads(response.read())
    finally:
        conn.close()


def check(binary: Path, *, with_grants=False):
    # Keep the path short enough for Unix sockets, including on macOS.
    with tempfile.TemporaryDirectory(prefix="c202-health-", dir="/tmp") as root:
        path = Path(root) / "db.sock"
        token = secrets.token_urlsafe(32)
        process = subprocess.Popen(
            [binary, "--c202", path],
            cwd=root,
            env={**os.environ, "ANECHOIC_C202_RUNTIME_TOKEN": token},
        )
        try:
            deadline = time.monotonic() + 5
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f"C202 exited with status {process.returncode}")
                try:
                    status, reply = health(path, token)
                    break
                except (FileNotFoundError, ConnectionRefusedError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.05)
            assert status == 200 and reply["ready"] is True
            instance = reply["server_instance"]
            assert isinstance(instance, str) and str(uuid.UUID(instance, version=4)) == instance
            assert uuid.UUID(instance).version == 4
            assert reply == {"ready": True, "server_instance": instance}
            assert health(path, token) == (200, reply)
            assert health(path, token, caller="C209")[0] == 403
            assert health(path, secrets.token_urlsafe(32))[0] == 403
            assert health(path, token, body='{"database":"not-open"}')[0] == 400
            assert set(Path(root).iterdir()) == {path}
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

    if not with_grants:
        return
    # An owner-pinned grants file must take precedence over the health-only UUID.
    with tempfile.TemporaryDirectory(prefix="c202-health-grants-", dir="/tmp") as tmp:
        root = Path(tmp).resolve()
        path = root / "db.sock"
        grants = root / "grants.json"
        configured = str(uuid.uuid4())
        with open(grants, "x", encoding="utf-8", opener=lambda name, flags: os.open(name, flags, 0o600)) as file:
            json.dump({"server_instance": configured, "create_database": [],
                       "open_database": []}, file)
        token = secrets.token_urlsafe(32)
        process = subprocess.Popen(
            [binary, "--c202", path, grants], cwd=root,
            env={**os.environ, "ANECHOIC_C202_RUNTIME_TOKEN": token},
        )
        try:
            deadline = time.monotonic() + 5
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f"C202 with grants exited with status {process.returncode}")
                try:
                    status, reply = health(path, token)
                    break
                except (FileNotFoundError, ConnectionRefusedError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.05)
            assert (status, reply) == (200, {"ready": True, "server_instance": configured})
            assert health(path, token) == (status, reply)
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(strict=True), with_grants="--with-grants" in sys.argv[2:])
    print("C202 process health checks passed")
