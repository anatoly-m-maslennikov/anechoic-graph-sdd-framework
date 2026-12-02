"""Current lifecycle catalog compatibility."""

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility import (
    DatabaseReader as DatabaseReader,
    KernelRead,
    current_project_catalog,
)


def open_project_database(binding, *, socket, instance, timeout, validate):
    return current_project_catalog(
        KernelRead(socket, instance, timeout=timeout), binding, validate
    )
