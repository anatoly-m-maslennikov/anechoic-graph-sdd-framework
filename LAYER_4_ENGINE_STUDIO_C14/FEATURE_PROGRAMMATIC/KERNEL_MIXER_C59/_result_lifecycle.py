import sys
from .kernel_query.kernel_query__shared import _result_lifecycle as _module

sys.modules[__name__] = _module
