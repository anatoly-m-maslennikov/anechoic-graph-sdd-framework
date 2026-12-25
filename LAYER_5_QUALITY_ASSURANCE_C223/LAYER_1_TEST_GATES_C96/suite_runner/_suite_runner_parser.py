"""Command-line arguments for the test suite."""

import argparse
import os
from pathlib import Path

SUITE_PHASES = (
    "preflight",
    "static",
    "dev-canary",
    "functional",
    "unit",
    "console",
    "image-tests",
    "canary",
)


def _suite_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--test-module", action="append", dest="test_modules", metavar="PATH"
    )
    parser.add_argument(
        "--phase",
        default="unit",
        choices=(*SUITE_PHASES, "image"),
    )
    parser.add_argument(
        "--studio-source-scope",
        action="store_true",
        help="use Beta source roots for Static checks that accept a source scope",
    )
    parser.add_argument(
        "--functional-suite", choices=("full", "fast"), default="full"
    )
    parser.add_argument(
        "--image-suite", choices=("full", "fast"), default="full"
    )
    parser.add_argument(
        "--required",
        action="store_true",
        help="run the configured required host selection with the unit phase",
    )
    parser.add_argument("--candidate-image")
    parser.add_argument("--canary-package", type=Path)
    parser.add_argument("--canary-project-root", type=Path)
    parser.add_argument("--canary-selection")
    parser.add_argument("--dev-canary-report", type=Path)
    parser.add_argument(
        "--dev-canary-context",
        help="Resume Dev E2E cases with a pinned release context.",
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "--compact",
        action="store_true",
        default=os.environ.get("ANECHOIC_TEST_OUTPUT") != "verbose",
        help="return a brief report and full log path (default)",
    )
    output.add_argument(
        "--verbose",
        action="store_false",
        dest="compact",
        help="print the full suite output",
    )
    parser.add_argument("--run-id")
    return parser
