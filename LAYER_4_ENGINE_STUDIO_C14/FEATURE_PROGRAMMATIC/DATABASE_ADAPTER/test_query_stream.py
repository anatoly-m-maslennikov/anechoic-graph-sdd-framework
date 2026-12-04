"""Controls for C112 stream terminal handling and cancellation."""

import asyncio
from contextlib import asynccontextmanager
from unittest.mock import patch

import pytest

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._read import (
    KernelReadError,
    ReadProtocol,
)


class Response:
    def __init__(self, lines, trailing=b""):
        self.lines = iter(lines)
        self.trailing = trailing
        self.closed = False

    async def readline(self):
        return next(self.lines, b"")

    async def read(self, _):
        return self.trailing


@asynccontextmanager
async def opened(response):
    try:
        yield response
    finally:
        response.closed = True


def consume(lines, trailing=b""):
    async def control():
        response = Response(lines, trailing)
        protocol = ReadProtocol("/tmp/test.sock", "instance")
        with patch(
            "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._transport.post_query_stream_async",
            side_effect=lambda *_: opened(response),
        ):
            frames = [
                frame async for frame in protocol.astream_query("SELECT 1", {})
            ]
        assert response.closed
        return frames

    return asyncio.run(control())


def test_stream_delivers_one_terminal_after_rows():
    frames = consume(
        [
            b'{"type":"columns","columns":[{"name":"x"}]}\n',
            b'{"type":"row","values":[1]}\n',
            b'{"type":"done","row_count":1}\n',
        ]
    )
    assert [frame["type"] for frame in frames] == ["columns", "row", "done"]


@pytest.mark.parametrize(
    "lines,trailing",
    [
        ([b'{"type":"columns","columns":[]}\n'], b""),
        (
            [
                b'{"type":"columns","columns":[]}\n',
                b'{"type":"done","row_count":1}\n',
            ],
            b"",
        ),
        (
            [
                b'{"type":"columns","columns":[]}\n',
                b'{"type":"done","row_count":0}\n',
            ],
            b"unexpected",
        ),
        ([b'{"type":"row","values":[1]}\n'], b""),
    ],
)
def test_stream_refuses_incomplete_or_contradictory_terminal(lines, trailing):
    with pytest.raises(KernelReadError):
        consume(lines, trailing)


def test_stream_surfaces_failure_after_rows():
    with pytest.raises(KernelReadError, match="query failed") as error:
        consume(
            [
                b'{"type":"columns","columns":[{"name":"v","type":"INTEGER"}]}\n',
                b'{"type":"row","values":[1]}\n',
                b'{"type":"error","code":"query_error","message":"query failed"}\n',
            ]
        )
    assert error.value.code == "query_error"


def test_async_stream_closes_after_cancelled_read():
    async def control():
        waiting = asyncio.Event()
        closed = asyncio.Event()

        class Pending:
            async def readline(self):
                waiting.set()
                await asyncio.Event().wait()

        @asynccontextmanager
        async def response(*_):
            try:
                yield Pending()
            finally:
                closed.set()

        protocol = ReadProtocol("/tmp/test.sock", "instance")
        with patch(
            "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._transport.post_query_stream_async",
            side_effect=response,
        ):
            stream = protocol.astream_query("SELECT 1", {})
            task = asyncio.create_task(anext(stream))
            await waiting.wait()
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            await stream.aclose()
        assert closed.is_set()

    asyncio.run(control())
