"""Bounded diagnostics for private and public HTTP runtime servers."""

from datetime import datetime, timezone
import json
import logging
import os


class SafeHttpFormatter(logging.Formatter):
    def __init__(self, component):
        super().__init__()
        self.component = component

    def format(self, record):
        level = record.levelname
        return json.dumps(
            {
                "timestamp": datetime.fromtimestamp(
                    record.created, timezone.utc
                ).isoformat(timespec="milliseconds"),
                "severity": level,
                "event": "http_server_" + record.funcName.lstrip("_"),
                "component": self.component,
                "operation": "http_server",
                "outcome": "failed"
                if level == "ERROR"
                else "degraded"
                if level == "WARNING"
                else "observed",
                "details": {},
            },
            separators=(",", ":"),
        )


def http_log_config(component):
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "safe": {"()": SafeHttpFormatter, "component": component}
        },
        "handlers": {
            "default": {
                "class": "logging.StreamHandler",
                "formatter": "safe",
                "stream": "ext://sys.stderr",
            }
        },
        "loggers": {"uvicorn": {"handlers": ["default"], "propagate": False}},
    }


def http_log_level():
    level = os.environ.get("ANECHOIC_LOG_LEVEL", "INFO")
    if level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
        raise ValueError("Invalid ANECHOIC_LOG_LEVEL")
    return level.lower()
