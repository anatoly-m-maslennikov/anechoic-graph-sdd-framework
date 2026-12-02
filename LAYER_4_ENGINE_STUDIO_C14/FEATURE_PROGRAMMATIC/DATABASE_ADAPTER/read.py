"""Open the admitted read surface for one selected Runtime credential."""

from ._project import project_catalog
from ._read import KernelReadError as KernelReadError, ReadProtocol
from ._transport import scoped_headers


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


def open_read(socket_path, instance_id, *, credential, timeout=None):
    operations, headers = scoped_headers(
        socket_path, instance_id, credential, {"C45", "C111"}
    )
    handle = _HANDLES.get((credential.component, operations))
    if handle is None:
        raise ValueError("Database read credential scope denied")
    return handle(
        ReadProtocol(
            socket_path, instance_id, timeout=timeout, headers=headers
        )
    )
