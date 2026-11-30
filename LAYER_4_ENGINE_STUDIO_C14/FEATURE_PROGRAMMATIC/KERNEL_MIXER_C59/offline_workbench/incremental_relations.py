import sys

from .relation_projection._package__shared import (
    incremental_relations as _module,
)

sys.modules[__name__] = _module
