"""Open the admitted write surface for one selected Runtime credential."""

from ._transport import scoped_headers
from ._write import (
    KernelWriteError as KernelWriteError,
    PublicationUpload,
    WriteProtocol,
)


_PUBLICATION_PATHS = {
    "startup_publication": "/database/startup-publication",
    "atom_publication": "/database/atom-publication",
    "rebuild_publication": "/database/rebuild-publication",
}
_WORKBENCH_OPERATIONS = frozenset(
    {
        "run",
        "page",
        "check",
        "schema",
        "load",
        "saved_list",
        "query_log_list",
        "query_log_get",
        "workspace_open",
        "workspace_list",
        "workspace_get",
        "view_create",
        "view_duplicate",
        "view_list",
        "view_get",
        "view_update",
        "view_run",
        "view_check",
        "view_fetch",
        "view_focus",
        "view_rename",
        "view_remove",
        "run_save",
        "view_run_save",
        "save_view",
        "view_save",
    }
)


class _PublicationWrite:
    def __init__(self, protocol, path):
        self._protocol = protocol
        self._path = path

    def upload(self, generation, *, allowance=None):
        return PublicationUpload(
            self._protocol, self._path, generation, allowance=allowance
        )


class _WorkbenchWrite:
    def __init__(self, protocol):
        self._protocol = protocol

    def operation(self, name, args, kwargs):
        return self._protocol.operation(name, args, kwargs)


def open_write(socket_path, instance_id, *, credential):
    operations, headers = scoped_headers(
        socket_path, instance_id, credential, {"C45", "C59"}
    )
    protocol = WriteProtocol(socket_path, instance_id, headers=headers)
    if credential.component == "C59":
        if operations == ("execute",):
            return protocol
        raise ValueError("Database write credential scope denied")
    if len(operations) == 1 and operations[0] in _PUBLICATION_PATHS:
        return _PublicationWrite(protocol, _PUBLICATION_PATHS[operations[0]])
    if set(operations) <= _WORKBENCH_OPERATIONS:
        return _WorkbenchWrite(protocol)
    raise ValueError("Database write credential scope denied")
