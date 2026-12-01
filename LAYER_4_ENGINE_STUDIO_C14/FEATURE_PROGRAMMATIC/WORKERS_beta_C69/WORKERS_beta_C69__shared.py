"""Command entry for the Beta generation Worker."""

import sys

from .generation.generation__shared import (
    _run,
    build as build,
    build_generation as build_generation,
)


sys.dont_write_bytecode = True


def main():
    from .worker_entry import main as run

    return run(_run)


if __name__ == "__main__":
    raise SystemExit(main())
