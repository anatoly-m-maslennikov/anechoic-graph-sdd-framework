import sys
from .kernel_query.kernel_query__shared import archive_catalog as _module

sys.modules[__name__] = _module
