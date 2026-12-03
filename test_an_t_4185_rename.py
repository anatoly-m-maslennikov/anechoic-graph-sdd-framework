"""Original AN-T-4185 graph fixture bindings used by the root replay."""

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
    component_rename_plan as component_rename_plan,
    rename_component_directory as rename_component_directory,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.directory_writer import (
    ComponentDirectoryGrant as ComponentDirectoryGrant,
)


def directory_witness(path):
    info = path.stat()
    return f"{info.st_dev}:{info.st_ino}"
