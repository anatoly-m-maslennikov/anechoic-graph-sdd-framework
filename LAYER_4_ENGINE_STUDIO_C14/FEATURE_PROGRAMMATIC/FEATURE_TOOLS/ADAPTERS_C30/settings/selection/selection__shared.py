"""Bind Project paths and validate native Manifest selections."""

from .native_project_selection import (
    ManifestIdentity as ManifestIdentity,
    NativeProjectSelection as NativeProjectSelection,
    discover_native_project as discover_native_project,
    is_native_control_name as is_native_control_name,
    rebind_native_selection as rebind_native_selection,
    resolve_native_project as resolve_native_project,
)
from .project_selection_paths import (
    SETTINGS_FILENAME as SETTINGS_FILENAME,
    _control_candidates as _control_candidates,
    _control_relative as _control_relative,
    _instance_id as _instance_id,
    _project_root as _project_root,
)

from .project_binding__pub import (
    select_project as select_project,
    with_storage_defaults as with_storage_defaults,
)

from .project_realization_options import (
    RealizationOptions as RealizationOptions,
    realization_options as realization_options,
)
