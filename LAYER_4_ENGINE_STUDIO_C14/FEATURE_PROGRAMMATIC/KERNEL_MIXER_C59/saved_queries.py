import sys
from .kernel_query.workspace_storage.workspace_storage__shared import (
    saved_queries as _module,
)

sys.modules[__name__] = _module
