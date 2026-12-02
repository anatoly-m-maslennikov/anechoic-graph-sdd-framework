"""Exercise the standalone Beta process with C115-owned fixtures."""

import http.client
import json
import os
import socket
import unittest

from c115_current_startup_support import CurrentStartupSupport


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path, timeout=3):
        super().__init__("private", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


def raw_request(path, route, payload, grant=None, *, caller=None, timeout=3):
    connection = UnixConnection(path, timeout)
    headers = {"Content-Type": "application/json"}
    if caller is not None:
        headers["X-Anechoic-Component"] = caller
    if grant is not None:
        headers["Authorization"] = f"Bearer {grant}"
    try:
        connection.request("POST", route, payload, headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def request(path, route, payload, grant=None, *, caller=None, timeout=3):
    status, body = raw_request(
        path, route, json.dumps(payload), grant, caller=caller, timeout=timeout
    )
    return status, json.loads(body)


class ProcessBoundary(unittest.TestCase):
    def test_scoped_project_and_operations(self):
        from c115_process_boundary import run_scoped_project_and_operations

        run_scoped_project_and_operations(self)

    def test_unsafe_socket_is_rejected_before_database_open(self):
        from c115_process_boundary import (
            run_unsafe_socket_is_rejected_before_database_open,
        )

        run_unsafe_socket_is_rejected_before_database_open(self)

    def test_missing_extension_does_not_start_the_server(self):
        from c115_process_boundary import (
            run_missing_extension_does_not_start_the_server,
        )

        run_missing_extension_does_not_start_the_server(self)

    def test_private_socket_and_transactions(self):
        from c115_process_boundary import run_private_socket_and_transactions

        run_private_socket_and_transactions(self)


SQL = (
    'SELECT reference, "content.summary" FROM atoms '
    "WHERE reference IN ('EX-S-1','EX-T-1') ORDER BY reference"
)
COLUMNS = [
    {"name": "reference", "type": "VARCHAR", "has_values": True},
    {"name": "content.summary", "type": "VARCHAR", "has_values": True},
]


class CapturedProjection(unittest.TestCase):
    def test_two_fixture_projects_and_transaction_recovery(self):
        from c115_projection_cases import (
            run_two_fixture_projects_and_transaction_recovery,
        )

        run_two_fixture_projects_and_transaction_recovery(
            self, request, SQL, COLUMNS
        )

    def _check_fixture_project_rollback(self, run, sockets):
        from c115_projection_cases import _check_fixture_project_rollback

        _check_fixture_project_rollback(self, run, sockets, request)

    def _check_fixture_project_pages(self, run, sockets):
        from c115_projection_cases import _check_fixture_project_pages

        _check_fixture_project_pages(self, run, sockets, request, COLUMNS)

    def _start_fixture_projects(self, root, processes, sockets):
        from c115_projection_cases import _start_fixture_projects

        _start_fixture_projects(self, root, processes, sockets, request)


class WorkbenchParity(unittest.TestCase):
    def test_grid_delivery_bookmarks_and_retained_lifecycle(self):
        from c115_workbench_grid import (
            run_grid_delivery_bookmarks_and_retained_lifecycle,
        )

        run_grid_delivery_bookmarks_and_retained_lifecycle(self)


class WorkspaceParity(unittest.TestCase):
    def test_workspace_revisions_results_and_restart(self):
        from c115_workspace_cases import (
            run_workspace_revisions_results_and_restart,
        )

        run_workspace_revisions_results_and_restart(self)


class HistoricalProjectionReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_HISTORICAL_PROJECTION_CONTROL"),
        "no independent historical Python projection control",
    )
    def test_independent_projection_counts_and_revision_rows(self):
        from c115_historical_projection import (
            run_independent_projection_counts_and_revision_rows,
        )

        run_independent_projection_counts_and_revision_rows(self)


class FrozenProjectProbe(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_FROZEN_DB"), "no frozen database supplied"
    )
    def test_disposable_copy_of_frozen_database(self):
        from c115_frozen_probe import run_disposable_copy_of_frozen_database

        run_disposable_copy_of_frozen_database(self)


class FrozenTiming(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_TIMING"), "timing run not requested"
    )
    def test_repeat_private_snapshot_timings(self):
        from c115_frozen_timing import run_repeat_private_snapshot_timings

        run_repeat_private_snapshot_timings(self)


class FrozenWireReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_CURRENT_WIRE"), "no Current wire capture supplied"
    )
    def test_replay_captured_wire_on_private_copy(self):
        from c115_wire_cases import run_replay_captured_wire_on_private_copy

        run_replay_captured_wire_on_private_copy(self)


class FrozenAtomPublicationReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_ATOM_PACKET"),
        "no Current Atom publication packet supplied",
    )
    def test_ordered_mutations(self):
        from c115_atom_replay import AtomReplay

        AtomReplay(self, request, raw_request).run()


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(
    os.environ.get("C115_CURRENT_STARTUP_SPECIMEN"),
    "no verified Current startup specimen supplied",
)
class CurrentStartupWire(CurrentStartupSupport, unittest.TestCase):
    def test_current_wire_with_null_selection(self):
        self._run_current_wire_with_null_selection()

    def test_bound_selection_rolls_back_and_pins_model(self):
        self._run_bound_selection_rolls_back_and_pins_model()

    def test_rejects_foreign_project_manifest_and_model_reference(self):
        self._run_rejects_foreign_project_manifest_and_model_reference()

    def test_rejects_malformed_and_foreign_status(self):
        self._run_rejects_malformed_and_foreign_status()

    def test_rejects_ticket_status_on_a_spec_carrier(self):
        self._run_rejects_ticket_status_on_a_spec_carrier()

    def test_scoped_runtime_still_blocks_pre_ready_writes(self):
        self._run_scoped_runtime_still_blocks_pre_ready_writes()
