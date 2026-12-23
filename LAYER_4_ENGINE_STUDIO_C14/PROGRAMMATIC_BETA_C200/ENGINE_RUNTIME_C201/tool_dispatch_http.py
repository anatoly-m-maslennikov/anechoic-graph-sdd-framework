"""Route a request only to the C218 port owned by its admitted Project."""

import json
from urllib.parse import urlsplit
from uuid import uuid4

from ..TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.tool_catalog import tool_catalog
from .project_readiness_http import selected_owner

MAX_REQUEST = 32 * 1024


def error(code, exchange=None):
    return {'error': code, 'exchange_id': exchange, 'trace_id': uuid4().hex}


def invocation(headers, stream):
    length = int(headers.get('content-length', '0'))
    if not 0 < length <= MAX_REQUEST:
        raise ValueError('Unsupported request size')
    try:
        request = json.loads(stream.read(length))
    except (UnicodeError, ValueError) as issue:
        raise ValueError('Malformed invocation body') from issue
    if (not isinstance(request, dict) or request.keys() != {'name', 'arguments', 'exchange_id'}
            or not isinstance(request['exchange_id'], str) or not request['exchange_id']
            or len(request['exchange_id']) > 128 or not isinstance(request['name'], str)):
        raise ValueError('Invalid invocation envelope')
    return request


class ToolDispatch:
    def __init__(self, tools, index):
        self.index, self.tools = index, tools
        for instance, tool in tools.items():
            owner = tool.basis.owner
            admission = owner.admission
            binding = index.get((str(admission.project_root), instance))
            if binding is None or binding[0] is not owner:
                raise ValueError('C218 port does not belong to the registered Project owner')

    def port(self, path, headers):
        target = urlsplit(path)
        if target.path != '/':
            return None, 404
        owner = selected_owner(self.index, target.query, headers.get('authorization', ''))
        if owner is None:
            return None, 404
        port = self.tools.get(owner.admission.scope.instance_id)
        if port is None:
            return None, 404
        return (port, 200) if owner.readiness is not None else (None, 503)

    def catalog(self, path, headers):
        port, status = self.port(path, headers)
        return (status, {'tools': tool_catalog()}) if port else (status, error('catalog_unavailable'))

    def invoke(self, path, headers, stream):
        exchange = None
        try:
            port, status = self.port(path, headers)
            if port is None:
                return status, error('route_unavailable')
            request = invocation(headers, stream)
            exchange = request['exchange_id']
            result = port.invoke(request['name'], request['arguments'])
            return 200, {'exchange_id': exchange, 'result': result}
        except (ValueError, TypeError):
            return 400, error('invalid_input', exchange)
        except Exception:  # noqa: BLE001 - terminal transport boundary, never replay the owner call
            # An owner call may have changed the file. Never retry it here.
            return 500, error('outcome_unknown', exchange)
