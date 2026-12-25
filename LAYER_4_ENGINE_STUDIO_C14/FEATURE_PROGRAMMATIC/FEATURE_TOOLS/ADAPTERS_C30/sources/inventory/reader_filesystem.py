"""Legacy import path for the File Adapter's inventory helpers."""

from ENGINE_STUDIO_C200.LIBRARIES.FILE_ADAPTER_C210._file_adapter_reader_filesystem import (
    InventoryReadError,
    _ReaderFilesystem,
)

__all__ = ("InventoryReadError", "_ReaderFilesystem")
