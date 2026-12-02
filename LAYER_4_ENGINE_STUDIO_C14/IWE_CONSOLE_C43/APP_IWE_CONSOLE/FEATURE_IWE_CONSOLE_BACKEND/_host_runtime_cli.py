"""Command-line output for validated shared host settings."""

import argparse
import json
from pathlib import Path
import sys


def main(argv=None) -> int:
    """Print validated settings for the shared host launcher."""
    from .host_runtime_config import (
        HostRuntimeConfigError,
        load_host_runtime_config,
    )

    parser = argparse.ArgumentParser(
        description="Read the machine-local shared MCP host configuration."
    )
    parser.add_argument("--host-settings", type=Path)
    args = parser.parse_args(argv)
    try:
        config = load_host_runtime_config(args.host_settings)
    except HostRuntimeConfigError:
        print("invalid_host_settings", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "source_path": str(config.source_path),
                "projects_root": str(config.projects_root),
                "http_port": config.http_port,
                "max_loaded_projects": config.max_loaded_projects,
                "shared_runtime_id": config.shared_runtime_id,
                "single_project": config.single_project,
                "workbench_storage": config.workbench_storage,
                "journal_storage": config.journal_storage,
                "log_level": config.log_level,
            }
        )
    )
    return 0
