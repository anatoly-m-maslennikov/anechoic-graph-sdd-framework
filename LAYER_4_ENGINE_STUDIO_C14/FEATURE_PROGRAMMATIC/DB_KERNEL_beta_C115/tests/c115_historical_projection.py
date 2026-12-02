"""Read-only historical projection checks on disposable database copies."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from test_process import request


def literal(text):
    return "'" + text.replace("'", "''") + "'"


def check_projection_rows(self, read, mode):
    rows = mode["python_only"] + [
        {"path": row[0], "python": row[1:]}
        for row in mode["discarded_benchmark_fixture"]
    ]
    paths = ",".join(literal(row["path"]) for row in rows)
    path_sql = "concat_ws('/', nullif(a.relative_path, ''), a.filename)"
    count = read("SELECT count(*) FROM atoms")[0][0]
    self.assertEqual(
        count,
        mode["counts"]["python"] + len(mode["discarded_benchmark_fixture"]),
    )
    selected = read(f"""SELECT {path_sql}, a.reference, r.stable_ref, r.exact_ref,
        a."header.state.status", a."header.state.version"
        FROM atoms a JOIN mrt_atom_references r USING (reference)
        WHERE {path_sql} IN ({paths}) ORDER BY 1""")
    self.assertEqual(
        selected,
        sorted([row["path"], *row["python"]] for row in rows),
    )
    return count, selected


def wait_for_projection(self, process, sock, name):
    for _ in range(2000):
        if process.poll() is not None:
            self.fail(f"{name} copy failed to start")
        if sock.exists():
            break
        time.sleep(0.005)
    else:
        self.fail(f"{name} copy did not become ready")


def run_projection_mode(self, mode, control, expected, digest):
    name = f"python-{mode['mode']}.duckdb"
    with tempfile.TemporaryDirectory(
        prefix="c115-proj-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        db, sock, grant = (
            root / "projection.duckdb",
            root / "s",
            root / "grant",
        )
        shutil.copyfile(control / name, db)
        wal = Path(str(db) + ".wal")
        shutil.copyfile(control / (name + ".wal"), wal)
        self.assertEqual(
            (digest(db), digest(wal)),
            (expected[name], expected[name + ".wal"]),
        )
        grant.write_text("owned-fixture-grant")
        grant.chmod(0o600)
        launched = time.perf_counter_ns()
        process = subprocess.Popen(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                "--fixture-grant",
                str(db),
                str(sock),
                "historical-projection",
                str(grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ]
        )
        try:
            wait_for_projection(self, process, sock, name)
            startup_ns = time.perf_counter_ns() - launched

            def read(sql):
                status, response = request(
                    sock,
                    "/database/read",
                    {
                        "instance_id": "historical-projection",
                        "sql": sql,
                    },
                )
                self.assertEqual(status, 200)
                self.assertIn("result", response)
                return response["result"]["rows"]

            count, selected = check_projection_rows(self, read, mode)
            return {
                "mode": mode["mode"],
                "checkpoint_sha256": expected[name],
                "wal_sha256": expected[name + ".wal"],
                "startup_ns": startup_ns,
                "source_rows": count,
                "matched_revision_rows": len(selected),
            }
        finally:
            process.terminate()
            process.wait(timeout=5)
