import sys

from .workbench_queries.sessions._package__shared import (
    shared_project_catalog as _module,
)

sys.modules[__name__] = _module
