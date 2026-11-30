import sys
from .kernel_model.schema_state.schema_state__shared import (
    _content_rules as _module,
)

sys.modules[__name__] = _module
