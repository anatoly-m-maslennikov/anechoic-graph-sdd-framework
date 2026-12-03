"""Wait for C115 fixture state and synchronize concurrent test calls."""

import threading
import time


def wait_for_socket(process, path):
    """Wait for the socket or report the owned process exit."""
    while True:
        status = process.poll()
        if status is not None:
            raise AssertionError(
                f"C115 fixture exited with status {status} before opening {path}"
            )
        if path.exists():
            return
        time.sleep(0.02)


def run_fixture_pair(operation):
    """Release two workers together and join them even if startup fails."""
    barrier = threading.Barrier(3)

    failures = [None, None]

    def run(index):
        try:
            barrier.wait()
        except threading.BrokenBarrierError:
            return
        try:
            operation(index)
        except Exception as error:
            failures[index] = error

    workers = [threading.Thread(target=run, args=(i,)) for i in range(2)]
    started = []
    try:
        for worker in workers:
            worker.start()
            started.append(worker)
        barrier.wait()
    except BaseException:
        barrier.abort()
        raise
    finally:
        for worker in started:
            worker.join()
    for error in failures:
        if error is not None:
            raise error


def wait_for_log_rows(read_rows, minimum):
    """Wait until the committed query log exposes the test's rows."""
    while True:
        rows = read_rows()
        if len(rows) >= minimum:
            return rows
        time.sleep(0.01)
