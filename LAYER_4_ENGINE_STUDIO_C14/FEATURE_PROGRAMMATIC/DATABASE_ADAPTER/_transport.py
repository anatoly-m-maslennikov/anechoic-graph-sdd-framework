"""Bounded HTTP transport for one private Project socket."""

import asyncio
import anyio
from contextlib import asynccontextmanager, closing, suppress
from http.client import HTTPConnection
from pathlib import Path
import socket

RESPONSE_LIMIT = 8 * 1024 * 1024


class _Connection(HTTPConnection):
    def __init__(self, path):
        super().__init__("private")
        self.path = str(path)

    def connect(self):
        stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            stream.setblocking(True)
            stream.connect(self.path)
        except OSError:
            stream.close()
            raise
        self.sock = stream


def post_json(socket_path, path, request, headers):
    """Post a JSON body over the private Kernel socket."""
    with closing(_Connection(socket_path)) as connection:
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


@asynccontextmanager
async def post_query_stream_async(socket_path, path, request, headers):
    """Own a cancellable, close-delimited private query response."""
    payload = request.encode("utf-8")
    if len(payload) > 16 * 1024 * 1024 or path != "/database":
        raise ValueError("Invalid query stream request")
    reader, writer = await asyncio.open_unix_connection(
        str(socket_path), limit=RESPONSE_LIMIT + 1
    )
    try:
        fields = {**headers, "Accept": "application/x-ndjson"}
        if any(
            not isinstance(key, str)
            or not isinstance(value, str)
            or "\r" in key
            or "\n" in key
            or ":" in key
            or "\r" in value
            or "\n" in value
            for key, value in fields.items()
        ):
            raise ValueError("Invalid query stream headers")
        head = (
            f"POST {path} HTTP/1.1\r\nHost: private\r\n"
            f"Content-Length: {len(payload)}\r\nConnection: close\r\n"
            + "".join(f"{key}: {value}\r\n" for key, value in fields.items())
            + "\r\n"
        ).encode("ascii")
        writer.write(head + payload)
        await writer.drain()
        response = await reader.readuntil(b"\r\n\r\n")
        if len(response) > 16384:
            raise ValueError("Invalid query response headers")
        lines = response[:-4].split(b"\r\n")
        if not lines or lines[0] != b"HTTP/1.1 200 OK":
            raise ValueError("Query stream was refused")
        content_types = []
        for line in lines[1:]:
            name, separator, value = line.partition(b":")
            if not separator:
                raise ValueError("Invalid query response headers")
            if name.lower() == b"content-type":
                content_types.append(value.strip().split(b";", 1)[0].lower())
            if name.lower() in (b"transfer-encoding", b"content-length"):
                raise ValueError("Invalid query stream framing")
        if content_types != [b"application/x-ndjson"]:
            raise ValueError("Invalid query stream content type")
        yield reader
    finally:
        writer.close()
        with anyio.CancelScope(shield=True), suppress(OSError):
            await writer.wait_closed()
