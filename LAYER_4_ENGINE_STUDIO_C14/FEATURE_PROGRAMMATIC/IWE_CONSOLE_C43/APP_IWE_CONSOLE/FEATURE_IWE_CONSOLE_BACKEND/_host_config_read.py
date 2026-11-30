import sys

from .workbench_queries.sessions.config._package__shared import (
    _host_config_read as _module,
)

sys.modules[__name__] = _module
