"""Temporary compatibility exports for legacy content-record tooling."""

from ENGINE_STUDIO_C200.LIBRARIES._content_records import (
    content_record_span,
    records_by_path,
    value_excluding_declared_children,
)

__all__ = [
    "content_record_span",
    "records_by_path",
    "value_excluding_declared_children",
]
