import sys
from .kernel_model.schema_state.schema_state__shared import (
    _graph_state as _module,
)

sys.modules[__name__] = _module
