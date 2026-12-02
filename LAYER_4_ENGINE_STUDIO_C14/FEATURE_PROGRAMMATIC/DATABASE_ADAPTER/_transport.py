"""Bounded HTTP transport for one private Project socket."""

from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
import socket

RESPONSE_LIMIT = 8 * 1024 * 1024


class _Connection(HTTPConnection):
    def __init__(self, path, timeout):
        super().__init__("private", timeout=timeout)
        self.path = str(path)

    def connect(self):
        stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            stream.settimeout(self.timeout)
            stream.connect(self.path)
        except OSError:
            stream.close()
            raise
        self.sock = stream


def post_json(socket_path, timeout, path, request, headers):
    """Post a JSON body over the private Kernel socket."""
    with closing(_Connection(socket_path, timeout)) as connection:
        connection.request("POST", path, request, headers)
        response = connection.getresponse()
        return response.status, response.read(RESPONSE_LIMIT + 1)


def scoped_headers(socket_path, instance_id, credential, callers):
    try:
        path = Path(socket_path)
        operations = credential.operations
        if (
            not path.is_absolute()
            or credential.socket_path != path
            or credential.instance_id != instance_id
            or not isinstance(instance_id, str)
            or not instance_id
            or credential.component not in callers
            or not isinstance(credential.token, str)
            or not credential.token
            or not isinstance(operations, tuple)
            or not operations
            or any(
                not isinstance(name, str) or not name for name in operations
            )
            or len(set(operations)) != len(operations)
        ):
            raise ValueError("Database credential binding denied")
        return operations, {
            "X-Anechoic-Component": credential.component,
            "Authorization": f"Bearer {credential.token}",
        }
    except (AttributeError, TypeError) as error:
        raise ValueError("Database credential binding denied") from error
