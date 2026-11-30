import sys
from .kernel_model.schema_state.schema_state__shared import (
    index_delta as _module,
)

sys.modules[__name__] = _module
