import sys

from .workbench_queries._package__shared import (
    registry_workbench_provider as _module,
)

sys.modules[__name__] = _module
