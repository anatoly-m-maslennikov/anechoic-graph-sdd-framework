"""Concurrent query and page checks on private frozen copies."""

import os
import shutil
import subprocess
import threading
import time

from test_process import request


def measure_concurrent_queries(self, sock, sql):
    barrier = threading.Barrier(3)
    observations = [None, None]

    def run(index):
        try:
            barrier.wait(timeout=10)
            start = time.perf_counter_ns()
            response = request(
                sock,
                "/database",
                {
                    "instance_id": "frozen",
                    "operation": "run",
                    "args": [sql],
                    "kwargs": {
                        "page_size": 1,
                        "result_delivery": "inline",
                    },
                },
            )
            observations[index] = {
                "elapsed_ns": time.perf_counter_ns() - start,
                "status": response[0],
                "body": response[1],
            }
        except Exception as error:
            observations[index] = {"failure": repr(error)}

    threads = [
        threading.Thread(target=run, args=(index,)) for index in range(2)
    ]
    for thread in threads:
        thread.start()
    barrier.wait(timeout=10)
    for thread in threads:
        thread.join(timeout=15)
    self.assertTrue(all(not thread.is_alive() for thread in threads))
    for observation in observations:
        self.assertIsNotNone(observation)
        self.assertEqual(observation.get("status"), 200, observation)
        self.assertIn("result", observation["body"])
    self.assertNotEqual(
        observations[0]["body"]["result"]["query_id"],
        observations[1]["body"]["result"]["query_id"],
    )
    return observations


def measure_pages(self, sock, observations):
    pages = []
    for observation in observations:
        result = observation["body"]["result"]
        before = time.perf_counter_ns()
        status, body = request(
            sock,
            "/database",
            {
                "instance_id": "frozen",
                "operation": "page",
                "args": [result["query_id"], 1],
                "kwargs": {
                    "page_size": 1,
                    "result_delivery": "inline",
                },
            },
        )
        pages.append(
            {
                "elapsed_ns": time.perf_counter_ns() - before,
                "status": status,
                "body": body,
            }
        )
        self.assertEqual(status, 200)
        self.assertIn("result", body)
    return pages


def measure_check(self, sock, sql):
    before = time.perf_counter_ns()
    status, body = request(
        sock,
        "/database",
        {
            "instance_id": "frozen",
            "operation": "check",
            "args": [sql],
            "kwargs": {},
        },
    )
    check = {
        "elapsed_ns": time.perf_counter_ns() - before,
        "status": status,
        "body": body,
    }
    self.assertEqual(status, 200)
    self.assertIn("result", body)
    return check


def start_frozen_copy(self, root, source, expected, digest):
    database, sock, grant = (
        root / "project.duckdb",
        root / "s",
        root / "grant",
    )
    shutil.copyfile(source, database)
    self.assertEqual(digest(database), expected)
    grant.write_text("disposable-fixture-grant", encoding="utf-8")
    grant.chmod(0o600)
    started = time.perf_counter_ns()
    process = subprocess.Popen(
        [
            os.environ["DB_KERNEL_BETA_BINARY"],
            "--fixture-grant",
            str(database),
            str(sock),
            "frozen",
            str(grant),
            os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
        ]
    )
    return process, sock, started


def wait_for_frozen(self, process, sock):
    for _ in range(400):
        if sock.exists():
            break
        if process.poll() is not None:
            self.fail("frozen database process exited before readiness")
        time.sleep(0.025)
    else:
        self.fail("frozen database process did not become ready")
