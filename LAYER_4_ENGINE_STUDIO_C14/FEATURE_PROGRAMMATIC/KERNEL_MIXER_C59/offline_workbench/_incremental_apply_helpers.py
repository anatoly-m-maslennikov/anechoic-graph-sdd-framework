import sys

from .relation_projection._package__shared import (
    _incremental_apply_helpers as _module,
)

sys.modules[__name__] = _module
