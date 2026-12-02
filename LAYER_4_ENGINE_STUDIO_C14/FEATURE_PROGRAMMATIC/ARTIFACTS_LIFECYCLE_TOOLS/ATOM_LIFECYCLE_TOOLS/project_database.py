"""Resolve the catalog using the explicitly admitted lifecycle transport."""

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
    open_read,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub import (
    open_project_database,
)


def open_lifecycle_database(
    binding,
    *,
    socket,
    instance,
    timeout,
    validate,
    credential=None,
    typed=False,
):
    if credential is None:
        if typed:
            raise KernelReadError(
                "Selected lifecycle catalog credential is required"
            )
        return open_project_database(
            binding,
            socket=socket,
            instance=instance,
            timeout=timeout,
            validate=validate,
        )
    handle = open_read(
        socket, instance, credential=credential, timeout=timeout
    )
    return handle.project_catalog(binding, validate)
