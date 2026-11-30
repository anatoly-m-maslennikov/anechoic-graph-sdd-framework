import sys
from .kernel_query.query_database.query_database__shared import (
    _saved_query_record as _module,
)

sys.modules[__name__] = _module
