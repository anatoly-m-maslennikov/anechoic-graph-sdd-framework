"""Open the admitted read surface for one selected Runtime credential."""

from ._project import project_catalog
from ._read import KernelReadError as KernelReadError, ReadProtocol
from ._transport import scoped_headers


class _QueryRead:
    """Dispatch only the query operations named in one read credential."""

    def __init__(self, protocol, operations):
        self._protocol = protocol
        self._operations = frozenset(operations)

    def operation(self, name, args, kwargs):
        if name not in self._operations or name not in {
            "check",
            "run",
            "page",
            "pin",
            "unpin",
            "drop",
        }:
            raise ValueError("Database query operation denied")
        if not isinstance(args, (list, tuple)) or not isinstance(kwargs, dict):
            raise TypeError("Invalid Database query arguments")
        if name == "run" and (
            kwargs.get("save", False) is not False or "name" in kwargs
        ):
            raise ValueError("Save must be handled by the Workbench owner")
        return self._protocol.query_operation(name, list(args), kwargs)

    def astream(self, sql, options):
        """Start one cancellable admitted Run."""
        if "run" not in self._operations:
            raise ValueError("Database query operation denied")
        if not isinstance(sql, str) or not isinstance(options, dict):
            raise TypeError("Invalid Database query arguments")
        if options.get("save", False) is not False or "name" in options:
            raise ValueError("Save must be handled by the Workbench owner")
        return self._protocol.astream_query(sql, options)


class _AtomBasisRead:
    def __init__(self, protocol):
        self._protocol = protocol

    def atom_basis(self, scope):
        return self._protocol.atom_basis(scope)


class _RebuildBasisRead:
    def __init__(self, protocol):
        self._protocol = protocol

    def rebuild_basis(self, target):
        return self._protocol.rebuild_basis(target)


class _CatalogRead:
    def __init__(self, protocol):
        self._protocol = protocol

    def lifecycle_catalog(self):
        return self._protocol.lifecycle_catalog()

    def lifecycle_atom_path(self, generation, reference):
        return self._protocol.lifecycle_atom_path(generation, reference)

    def project_catalog(self, binding, validate):
        return project_catalog(self._protocol, binding, validate, typed=True)


_HANDLES = {
    ("C45", ("atom_basis",)): _AtomBasisRead,
    ("C45", ("rebuild_basis",)): _RebuildBasisRead,
    ("C111", ("select",)): _CatalogRead,
}


def open_read(socket_path, instance_id, *, credential):
    operations, headers = scoped_headers(
        socket_path, instance_id, credential, {"C45", "C111"}
    )
    if credential.component == "C45" and set(operations) <= {
        "check",
        "run",
        "page",
        "pin",
        "unpin",
        "drop",
    }:
        return _QueryRead(
            ReadProtocol(socket_path, instance_id, headers=headers), operations
        )
    handle = _HANDLES.get((credential.component, operations))
    if handle is None:
        raise ValueError("Database read credential scope denied")
    return handle(ReadProtocol(socket_path, instance_id, headers=headers))
