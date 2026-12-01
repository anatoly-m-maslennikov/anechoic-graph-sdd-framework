"""Expose mounted settings to Setup and Release through a process boundary."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys


def _arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("read", "create", "timeouts"))
    parser.add_argument("mounted_root", type=Path, nargs="?")
    parser.add_argument("--filename")
    args = parser.parse_args(argv)
    if args.mounted_root is None and (
        args.action != "timeouts" or args.filename is not None
    ):
        parser.error("mounted_root is required")
    return args


def _create(path, parse, write):
    fields = json.loads(sys.stdin.read(4097))
    if not isinstance(fields, dict):
        raise ValueError("invalid container settings fields")
    timeouts = fields.pop("timeouts", {})
    lifecycle = fields.pop("atom_lifecycle", {})
    config = parse(
        {
            "container": fields,
            "timeouts": timeouts,
            "atom_lifecycle": lifecycle,
        }
    )
    container = asdict(config)
    container.pop("timeouts")
    container.pop("atom_lifecycle")
    for key in ("build", "startup", "readiness"):
        container.pop(f"{key}_timeout_seconds")
    content = "schema_version = 1\n\n[container]\n" + "".join(
        f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
        for key, value in container.items()
        if value is not None
    )
    content += "\n[timeouts]\n" + "".join(
        f"{key} = {json.dumps(value)}\n"
        for key, value in config.timeouts.model_dump().items()
    )
    content += "\n[atom_lifecycle]\n" + "".join(
        f"{key} = {json.dumps(value)}\n"
        for key, value in config.atom_lifecycle.model_dump().items()
    )
    write(path, content, validate=parse, replace_existing=False)
    return config


def main(argv=None):
    args = _arguments(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from runtime_settings_CS7.runtime_settings_CS7__public import (
        CONTAINER_SETTINGS_FILENAME,
        parse_container_settings,
        read_container_settings,
    )  # fmt: skip
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
        settings.settings_carrier__pub import (
        write_settings_carrier,
    )  # fmt: skip

    from runtime_settings_CS7.runtime_settings_CS7__public import (
        runtime_timeout_values,
    )

    try:
        config = (
            read_container_settings(args.mounted_root, filename=args.filename)
            if args.mounted_root is not None
            else None
        )
        if args.action == "timeouts":
            print(json.dumps(runtime_timeout_values(config)))
            return 0
        if args.action == "create":
            if config is not None:
                raise FileExistsError("Mounted container settings exist")
            config = _create(
                args.mounted_root / CONTAINER_SETTINGS_FILENAME,
                parse_container_settings,
                write_settings_carrier,
            )
        if config is None:
            print("null")
        else:
            values = asdict(config)
            values["timeouts"] = config.timeouts.model_dump()
            values["atom_lifecycle"] = config.atom_lifecycle.model_dump()
            print(json.dumps(values))
    except FileExistsError as error:
        print(str(error), file=sys.stderr)
        return 3
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
