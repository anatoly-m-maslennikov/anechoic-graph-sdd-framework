import sys
from .kernel_query.query_database.query_database__shared import (
    result_delivery as _module,
)

sys.modules[__name__] = _module
