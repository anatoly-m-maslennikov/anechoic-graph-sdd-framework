"""Test Suite public interface."""

if __package__:
    from .gate_suite import main as _main
else:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from LAYER_1_TEST_GATES_C96.gate_suite import (
        main as _main,
    )

if __name__ == "__main__":
    raise SystemExit(_main())
