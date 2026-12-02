"Exercise lifecycle operations through the real API process and HTTP peers."

import json
import os
from pathlib import Path
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from hashlib import sha256
from http.server import BaseHTTPRequestHandler

import httpx2

ENGINE = Path(__file__).resolve().parents[3]
MANIFEST = b"Bound Project Manifest\n"
DIGEST = sha256(MANIFEST).hexdigest()
MODULE = "FEATURE_PROGRAMMATIC.API_MIXER_beta_C91.API_MIXER_beta_C91__shared"


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        result = {"instance_id": "instance", "pid": os.getpid()}
        if self.server.kind == "db":
            result.update(
                manifest_sha256=DIGEST, ready=True, generation="generation"
            )
        else:
            result["startup_replay_pending"] = False
            result["watcher_active"] = True
        self.reply({"result": result})

    def do_POST(self):
        self.server.requests.append(
            (
                self.path,
                json.loads(
                    self.rfile.read(int(self.headers["Content-Length"]))
                ),
            )
        )
        self.reply(self.server.response)

    def reply(self, value):
        data = (
            value if isinstance(value, bytes) else json.dumps(value).encode()
        )
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class LifecycleTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/tmp")
        self.root = Path(self.temp.name).resolve()
        (self.root / "manifest").write_bytes(MANIFEST)
        self.servers = []
        for kind in ("db", "jobs"):
            path = self.root / (kind + ".sock")
            server = Server(str(path), Handler)
            os.chmod(path, 0o600)
            server.kind, server.requests = kind, []
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.servers.append(server)
        self.jobs = self.servers[1]
        self.jobs.response = {
            "result": {
                "write_state": "known",
                "projection": {"state": "ready"},
                "lifecycle": {
                    "outcome": "completed",
                    "savedDraft": {"ref_id": "EX-S-1"},
                },
            }
        }
        (self.root / "peers.ready").touch(mode=0o600)
        self.binding = {
            "root": str(self.root),
            "control_root": "control",
            "manifest_path": "manifest",
            "manifest_sha256": DIGEST,
            "project_prefix": "AN",
        }
        self.start_api()
        self.wait_ready()

    def start_api(self):
        args = [
            sys.executable,
            "-B",
            "-P",
            "-m",
            MODULE,
            "--role",
            "api",
            "--socket",
            str(self.root / "api.sock"),
            "--instance-id",
            "instance",
            "--project-root",
            str(self.root),
            "--control-root",
            "control",
            "--manifest-path",
            "manifest",
            "--manifest-sha256",
            DIGEST,
            "--project-prefix",
            "AN",
        ]
        env = {
            **os.environ,
            "PYTHONPATH": str(ENGINE),
            "ANECHOIC_LOG_LEVEL": "ERROR",
        }
        env.pop("ANECHOIC_BETA_DIRECT_MANIFEST", None)
        self.process = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            env=env,
            cwd=ENGINE,
            stderr=subprocess.PIPE,
        )
        self.api = httpx2.Client(
            transport=httpx2.HTTPTransport(uds=str(self.root / "api.sock")),
            base_url="http://private",
            trust_env=False,
            timeout=10,
        )

    def wait_ready(self):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                self.fail(self.process.stderr.read().decode())
            if (self.root / "api.sock").exists():
                try:
                    if self.api.get("/health").json().get("state") == "ready":
                        return
                except httpx2.TransportError:
                    pass
            time.sleep(0.05)
        self.fail("API did not start")

    def tearDown(self):
        self.api.close()
        self.process.stdin.close()
        self.process.wait(timeout=10)
        self.process.stderr.close()
        for server in self.servers:
            server.shutdown()
            server.server_close()
        self.temp.cleanup()

    def call(self, name, args, **changes):
        envelope = {
            "name": name,
            "arguments": args,
            "instance_id": "instance",
            "session_id": None,
            "public_base_url": None,
            "asserted_project_root": None,
        }
        return self.api.post("/tools", json=envelope | changes).json()

    def test_catalog_lists_only_direct_lifecycle_tools(self):
        tools = self.api.get(
            "/tools", params={"instance_id": "instance"}
        ).json()["result"]["tools"]
        schema = json.loads(
            (
                ENGINE
                / "FEATURE_PROGRAMMATIC"
                / "API_MIXER_beta_C91"
                / "query_run.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(
            schema,
            next(
                tool["inputSchema"]
                for tool in tools
                if tool["name"] == "query_run"
            ),
        )
        self.assertEqual(
            {
                "atom_lifecycle_create_update_atom",
                "atom_lifecycle_change_atom_status",
            },
            {
                item["name"]
                for item in tools
                if item["name"].startswith("atom_lifecycle_")
            },
        )

    def test_backend_runs_two_native_tools_without_lifecycle_job(
        self,
    ):
        (self.root / "control").mkdir()
        model = {"bindings": {"declarations": [], "endpoints": {}}}
        component = {
            "component_id": "C00",
            "parent": None,
            "source_path": None,
            "fields": None,
            "extra": None,
            "sha256": DIGEST,
            "ref": "AN-S-1@1",
        }
        self.servers[0].response = {
            "result": {
                "rows": [
                    [
                        "generation",
                        json.dumps(model),
                        json.dumps({"project": {}}),
                        json.dumps([component]),
                    ]
                ]
            }
        }
        created = self.call(
            "atom_lifecycle_create_update_atom",
            {
                "header": {
                    "atom_family": "SPEC",
                    "container": {"component": "C00"},
                    "tier": 2,
                    "context": {"lens": "DES"},
                },
                "summary": "API candidate",
            },
        )["result"]["value"]
        draft = created["source"]
        changed = self.call(
            "atom_lifecycle_change_atom_status",
            {"atom_id": draft["ref_id"], "target_status": "ready"},
        )["result"]["value"]
        self.assertEqual(changed["publication"]["state"], "pending")
        ready = changed["source"]["saved"]
        self.assertFalse((self.root / draft["path"]).exists())
        self.assertIn("status: ready", (self.root / ready["path"]).read_text())
        self.assertEqual(
            [path for path, _ in self.servers[0].requests],
            ["/database/read"] * 2,
        )
        self.assertEqual(self.jobs.requests, [])

    def test_invalid_inputs_and_project_binding_are_rejected(self):
        for args in (
            {},
            {"atom_id": None, "target_status": "active"},
            {
                "atom_id": "AN-S-1@1-draft",
                "target_status": "active",
                "extra": 1,
            },
            {"atom_id": "AN-S-1@1-draft", "target_status": 5},
        ):
            response = self.call("atom_lifecycle_change_atom_status", args)
            self.assertEqual("tool_input_invalid", response["error"]["code"])
        response = self.call(
            "atom_lifecycle_change_atom_status",
            {"atom_id": "AN-S-1", "target_status": "archived"},
            instance_id="other",
        )
        self.assertEqual("value_error", response["error"]["code"])
        self.assertEqual([], self.jobs.requests)

    def test_changed_manifest_refuses_before_catalog_lookup(self):
        (self.root / "manifest").write_bytes(b"Changed Manifest\n")
        response = self.call(
            "atom_lifecycle_create_update_atom",
            {"summary": "Refuse stale write"},
        )
        self.assertEqual(
            "project_manifest_reload_required", response["error"]["code"]
        )
        self.assertEqual([], self.servers[0].requests)
        self.assertEqual([], self.jobs.requests)


if __name__ == "__main__":
    unittest.main()
