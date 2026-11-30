import sys

from .workbench_queries.providers._package__shared import (
    registry_lifecycle_provider as _module,
)

sys.modules[__name__] = _module
