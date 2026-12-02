import asyncio
import pytest

from FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.STUDIO_INGRESS_C117__shared import (
    _start,
)


def test_failed_peer_start_is_reported_and_reaped(tmp_path):
    async def check():
        with pytest.raises(RuntimeError, match="exited before readiness"):
            await _start(
                "nonexistent_anechoic_test_module", tmp_path / "peer.sock"
            )

    asyncio.run(check())
