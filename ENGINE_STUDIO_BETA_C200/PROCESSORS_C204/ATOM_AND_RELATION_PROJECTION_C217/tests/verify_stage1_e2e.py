"""Run the native Stage 1 end-to-end cases from an isolated checkout."""

import argparse
import subprocess
import sys
from pathlib import Path

CASES = (
    ("runtime_canon_refresh_process.py", ("--blueprint",)),
    ("runtime_services_process.py", None),
    ("runtime_service_lifecycle_process.py", ()),
    ("runtime_shared_routing_process.py", None),
    ("runtime_discovery_process.py", ()),
    ("runtime_decision_tools_process.py", ()),
    ("runtime_project_config_intake_process.py", ()),
)


def verify(inputs, blueprint):
    directory = Path(__file__).resolve().parent
    for script, blueprint_flags in CASES:
        tail = (
            ()
            if blueprint_flags is None
            else (*blueprint_flags, str(blueprint))
        )
        print(f"RUN {script}", flush=True)
        subprocess.run(
            [sys.executable, "-B", str(directory / script), *inputs, *tail],
            check=True,
        )
        print(f"PASS {script}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    names = (
        "binary",
        "model",
        "package",
        "lean",
        "formal_package",
        "rule_package",
        "root",
        "studio",
    )
    for name in (*names, "blueprint"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(
        [str(getattr(args, name).resolve(strict=True)) for name in names],
        args.blueprint.resolve(strict=True),
    )


if __name__ == "__main__":
    main()
