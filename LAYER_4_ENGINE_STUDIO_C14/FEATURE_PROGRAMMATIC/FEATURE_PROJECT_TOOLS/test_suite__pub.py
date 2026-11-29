"""Test Suite public interface."""

CHECK_MODULE_SIZE = False
CHECK_TEST_PACKAGE_IMPORTS = True

if __package__:
    from .test_suite__shared import main as _main
else:
    from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
        main as _main,
    )

if __name__ == "__main__":
    raise SystemExit(_main())
