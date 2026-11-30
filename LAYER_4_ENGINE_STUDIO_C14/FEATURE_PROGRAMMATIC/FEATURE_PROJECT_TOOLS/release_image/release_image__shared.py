"""Studio canary deadline settings."""

import os
from pathlib import Path

from .dev_canary import run_dev_canary as run_dev_canary

APP = Path(
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP"
)
IMAGE_DEADLINES = "ANECHOIC_TEST_IMAGE_DEADLINES"


def image_deadline_mode(environment) -> str:
    return "0" if environment.get(IMAGE_DEADLINES, "0") == "0" else "1"


def image_timeout(seconds: float, environment=None) -> float | None:
    return (
        seconds
        if image_deadline_mode(
            os.environ if environment is None else environment
        )
        == "1"
        else None
    )
