"""Read-only historical projection checks on disposable database copies."""

import hashlib
import json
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


def run_independent_projection_counts_and_revision_rows(self):
    from c115_historical_projection import run_projection_mode

    control = Path(os.environ["C115_HISTORICAL_PROJECTION_CONTROL"])
    expected = {
        "row-parity.json": "3646cd1b6d6a7e0f820e10f7b6ead9f3db7e51450fffa7b5e57b3c9ff9e4b5d0",
        "python-load.duckdb": "534af6acbf4f420f58c2ecdb9c74d48b6d06d10454d694dc99acc6e5921422a4",
        "python-load.duckdb.wal": "9e4aeb9731269440d0d306ccc0dbca1fed07ea60105ddc0223fc93649c88170a",
        "python-skip.duckdb": "96f2cdbc69d698098866696825dffc9d3cd45872a1be3482bd1cc8e5e856b5e4",
        "python-skip.duckdb.wal": "a03511b7b64e9d1c962c7349cb13f84f71f38a2e9c5a46f30393df3f1a46bea7",
    }

    def digest(path):
        with path.open("rb") as file:
            return hashlib.file_digest(file, "sha256").hexdigest()

    def verify():
        self.assertEqual(
            {name: digest(control / name) for name in expected}, expected
        )

    verify()
    capture = json.loads((control / "row-parity.json").read_text())
    observed = []
    for mode in capture["modes"]:
        observed.append(
            run_projection_mode(self, mode, control, expected, digest)
        )
    verify()
    print(
        "C115_HISTORICAL_PROJECTION="
        + json.dumps(
            {
                "snapshot": capture["snapshot"],
                "source_comparison_sha256": expected["row-parity.json"],
                "observed": observed,
                "limits": "historical Python projected SQL reads on recovered copies",
            },
            sort_keys=True,
        ),
        flush=True,
    )
