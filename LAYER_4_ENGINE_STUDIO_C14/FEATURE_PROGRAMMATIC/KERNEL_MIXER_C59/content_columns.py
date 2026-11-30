import sys
from .kernel_graph.projection_rows.projection_rows__shared import (
    content_columns as _module,
)

sys.modules[__name__] = _module
