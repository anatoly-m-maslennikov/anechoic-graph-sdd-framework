"""Exact compatibility bindings; selected callers use the leaf factories."""

from ._project import DatabaseReader as DatabaseReader, project_catalog
from ._read import KernelRead as KernelRead, KernelReadError as KernelReadError
from ._read import read_spec_page as read_spec_page
from ._write import (
    KernelWrite as KernelWrite,
    KernelWriteError as KernelWriteError,
    stage_spec_batch as stage_spec_batch,
)


def current_project_catalog(kernel, binding, validate):
    return project_catalog(kernel, binding, validate, typed=False)
