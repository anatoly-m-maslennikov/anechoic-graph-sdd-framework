"""Legacy import path for the File Adapter's inventory helpers."""

from ENGINE_STUDIO_C200.LIBRARIES._file_adapter_reader_filesystem import (
    InventoryReadError,
    _ReaderFilesystem,
)

__all__ = ("InventoryReadError", "_ReaderFilesystem")
