import sys
from .kernel_model.kernel_model__shared import declaration_cfel as _module

sys.modules[__name__] = _module
