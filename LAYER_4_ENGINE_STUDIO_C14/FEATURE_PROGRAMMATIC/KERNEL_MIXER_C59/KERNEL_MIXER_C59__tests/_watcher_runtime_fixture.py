"""Expose the Current watcher owner effects used by C59 tests."""

from unittest.mock import patch

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime import (
    NativeQueryRuntime,
)


def new_watcher_runtime():
    return NativeQueryRuntime.__new__(NativeQueryRuntime)


def stage_watcher_entry(owner, store, entry):
    return NativeQueryRuntime._stage_watcher_entry(owner, store, entry)


def watcher_entry(owner, receipt, *, selection):
    return NativeQueryRuntime._watcher_entry(
        owner, receipt, selection=selection
    )


def admitted_watcher_manifest():
    return patch(
        "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime.check_native_manifest"
    )
