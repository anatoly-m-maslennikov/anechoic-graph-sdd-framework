"""Exercise live projection updates while the real Archive Worker is \
delayed."""

from pathlib import Path
from shutil import copytree
import subprocess
import sys
import tempfile
import unittest

from ._archive_cases_1 import ArchiveCases1
from ._archive_cases_2 import ArchiveCases2
from ._archive_cases_3 import ArchiveCases3
from ._archive_process_fixture import ArchiveProcessFixture
from ._archive_sources import (
    API as API,
    ENGINE as ENGINE,
    INSTANCE as INSTANCE,
    OWNER as OWNER,
    write_manifest as write_manifest,
    write_ticket as write_ticket,
)


class ArchiveProcessTests(
    ArchiveProcessFixture,
    ArchiveCases1,
    ArchiveCases2,
    ArchiveCases3,
    unittest.TestCase,
):
    def setUp(self):
        self.directory = Path(
            self.enterContext(
                tempfile.TemporaryDirectory(prefix="ane-archive-", dir="/tmp")
            )
        ).resolve()
        self.root = self.directory / "project"
        self.root.mkdir()
        manifest = write_manifest(self.root)
        self.control = manifest.parent
        self.tickets = self.control / "__TICKETS" / "TASKS"
        self.seed_tickets()
        self.prepare_process(manifest)

    def call(self, client, name, arguments):
        return client.post(
            "/tools",
            json={
                "name": name,
                "arguments": arguments,
                "instance_id": INSTANCE,
                "session_id": "archive-test",
                "public_base_url": None,
                "asserted_project_root": None,
            },
        ).json()

    def rows(self, client):
        query = {
            "sql": (
                'SELECT reference, status_group, "content.summary" '
                "FROM main.atoms "
                "WHERE reference LIKE 'AN-T-%' ORDER BY reference"
            ),
            "result_delivery": "inline",
        }
        result = self.call(client, "query_run", query)
        return result["result"]["value"]["rows"]

    def assert_api_refusal(self, message, *extra):
        command = [
            sys.executable,
            "-B",
            "-P",
            "-m",
            API,
            *self.arguments,
            "--role",
            "api",
            *extra,
        ]
        result = subprocess.run(
            command,
            cwd=ENGINE,
            env=self.env,
            input="",
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn(message, result.stderr)
        self.assertFalse((self.directory / "api.sock").exists())

    def peer_ids(self):
        database = self.client("db.sock").get("/health").json()["result"]
        jobs = self.client("jobs.sock").get("/health").json()["result"]
        return database["pid"], jobs["pid"]

    def test_direct_lifecycle_reads_the_published_catalog(self):
        declarations = Path(
            "ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9/_DOM/CONT"
        )
        copytree(
            ENGINE.parent / "_anechoic_anechoic" / declarations,
            self.control / declarations,
        )
        owner = self.start(OWNER)
        self.wait(
            (self.directory / "peers.ready").is_file,
            owner,
            "peer owner did not become ready",
            timeout=90,
        )
        _, client, _ = self.ready_api()
        self.check_direct_transitions(
            client,
            {
                "atom_family": "SPEC",
                "container": {"component": "C00"},
                "context": {"lens": "DES"},
                "tier": 2,
            },
            ("ready", "active", "archived"),
        )
        self.check_direct_transitions(
            client,
            {
                "atom_family": "TKT",
                "container": {"component": "C00"},
                "context": {"template": "task"},
                "priority": 2,
            },
            ("in_queue", "active", "done", "archived"),
        )

    def check_direct_transitions(self, client, header, targets):
        reply = self.call(
            client,
            "atom_lifecycle_create_update_atom",
            {
                "header": header,
                "summary": "Verify the published lifecycle catalog",
            },
        )
        self.assertIn("result", reply, reply)
        draft = reply["result"]["value"]["source"]
        for target in targets:
            reply = self.call(
                client,
                "atom_lifecycle_change_atom_status",
                {"atom_id": draft["ref_id"], "target_status": target},
            )
            self.assertIn("result", reply, reply)
            value = reply["result"]["value"]
            self.assertFalse((self.root / draft["path"]).exists())
            draft = value["source"]["saved"]
            self.assertIn(
                f"status: {target}", (self.root / draft["path"]).read_text()
            )
            self.assertEqual("pending", value["publication"]["state"])

    def ready_api(self):
        process = self.start(
            API, "--role", "api", "--blacklist", "query_schema"
        )
        self.wait(
            (self.directory / "api.sock").is_socket,
            process,
            "API did not start",
        )
        client = self.client("api.sock")

        def ready():
            value = client.get("/health").json()
            return (
                value
                if value.get("state") == "ready"
                and not value.get("archive_pending")
                else None
            )

        health = self.wait(
            ready, process, "projection did not settle", timeout=90
        )
        return process, client, health
