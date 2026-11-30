import sys

from .relation_projection._package__shared import (
    _relation_fact_index as _module,
)

sys.modules[__name__] = _module
