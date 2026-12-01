"""Check that the opt-in HTTP MCP service is ready and accepts a session."""

import asyncio
from contextlib import suppress
import os


def _mark(stage):
    # Docker retains probe output even if the process is killed mid-request.
    with suppress(OSError, ValueError):
        print(stage, flush=True)


async def check():
    import httpx2
    from runtime_settings_CS7.runtime_settings_CS7__public import (
        runtime_timeout,
    )
    from mcp.client.session import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    async with httpx2.AsyncClient(
        trust_env=False,
        follow_redirects=False,
        timeout=runtime_timeout("probe"),
    ) as client:
        _mark("ANECHOIC_HEALTH_HTTP_STARTED")
        try:
            response = await client.get(
                "http://127.0.0.1:8092/anechoic/health"
            )
        except httpx2.ConnectError:
            _mark("ANECHOIC_HEALTH_HTTP_CONNECT_FAILED")
            raise
        except httpx2.TimeoutException:
            _mark("ANECHOIC_HEALTH_HTTP_TIMED_OUT")
            raise
        _mark("ANECHOIC_HEALTH_HTTP_RESPONDED")
        status = response.json()
        if isinstance(status, dict) and status.get("state") == "degraded":
            raise RuntimeError("ANECHOIC_HEALTH_BLOCKED: runtime degraded")
        if (
            response.status_code != 200
            or not isinstance(status, dict)
            or status.get("state") != "ready"
        ):
            raise RuntimeError("MCP service is not ready")
        _mark("ANECHOIC_HEALTH_MCP_PROBE")
        await _probe_mcp(
            client,
            streamable_http_client,
            ClientSession,
            runtime_timeout("request"),
        )


async def _probe_mcp(client, streamable_http_client, client_session, timeout):
    try:
        async with (
            asyncio.timeout(timeout),
            streamable_http_client(
                "http://127.0.0.1:8092/anechoic/mcp", http_client=client
            ) as streams,
            client_session(*streams) as session,
        ):
            _mark("ANECHOIC_HEALTH_MCP_INITIALIZE_STARTED")
            await session.initialize()
            _mark("ANECHOIC_HEALTH_MCP_PING_STARTED")
            await session.send_ping()
            _mark("ANECHOIC_HEALTH_MCP_PING_COMPLETED")
    except Exception as error:
        raise RuntimeError(
            "ANECHOIC_HEALTH_BLOCKED: MCP initialization or ping failed"
        ) from error


if (
    __name__ == "__main__"
    and os.getenv("ANECHOIC_MCP_HTTP_HEALTHCHECK") == "1"
):
    asyncio.run(check())
