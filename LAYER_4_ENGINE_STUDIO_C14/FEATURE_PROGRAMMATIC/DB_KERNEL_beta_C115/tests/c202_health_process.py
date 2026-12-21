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


def check(binary: Path):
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
                    assert health(path, token) == (200, {"ready": True})
                    break
                except (FileNotFoundError, ConnectionRefusedError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.05)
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


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(strict=True))
    print("C202 process health checks passed")
