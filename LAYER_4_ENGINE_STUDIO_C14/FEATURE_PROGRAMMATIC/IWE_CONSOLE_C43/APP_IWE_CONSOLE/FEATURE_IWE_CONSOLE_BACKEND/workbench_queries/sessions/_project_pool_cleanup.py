"""Close pooled Project gateways and preserve cancellation semantics."""

import asyncio
from concurrent.futures import CancelledError as FutureCancelledError
from typing import Any


async def close_gateway(
    selection: Any | None, gateway: Any, operation: str, *, report
) -> bool:
    closing = asyncio.create_task(gateway.close())
    try:
        await asyncio.shield(closing)
        return True
    except asyncio.CancelledError:
        await asyncio.shield(closing)
        raise
    except FutureCancelledError:
        raise
    except Exception as error:
        report(selection, error, operation)
        return False


async def cleanup_gateway(
    selection: Any, gateway: Any, operation: str, *, report
) -> None:
    if gateway is not None:
        await close_gateway(selection, gateway, operation, report=report)
