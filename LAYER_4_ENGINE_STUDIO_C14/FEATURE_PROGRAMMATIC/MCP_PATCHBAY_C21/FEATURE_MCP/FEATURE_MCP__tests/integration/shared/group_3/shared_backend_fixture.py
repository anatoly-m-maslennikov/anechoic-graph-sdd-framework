"""Exercise the shared Backend contract without opening a second process."""

from contextlib import asynccontextmanager

import httpx2

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.\
    shared_backend_process \
    import create_app  # fmt: skip
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
    SharedBackendGateway,
)


@asynccontextmanager
async def backend_gateway(config, session_factory):
    app = create_app(config, gateway_factory=session_factory)
    gateway = SharedBackendGateway(config)
    async with app.router.lifespan_context(app):
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app),
            base_url="http://anechoic-backend",
        ) as client:
            gateway._http = client
            await gateway._load_catalog()
            yield gateway
