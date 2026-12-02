"""Expose mounted settings to Setup and Release through a process boundary."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys


def _arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("read", "create", "timeouts", "retention")
    )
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
    sections = {
        name: fields.pop(name, {})
        for name in ("timeouts", "atom_lifecycle", "retention")
    }
    config = parse({"container": fields, **sections})
    container = asdict(config)
    for name in sections:
        container.pop(name)
    for key in ("build", "startup", "readiness"):
        container.pop(f"{key}_timeout_seconds")
    content = "schema_version = 1\n\n[container]\n" + "".join(
        f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
        for key, value in container.items()
        if value is not None
    )
    for name in sections:
        content += f"\n[{name}]\n" + "".join(
            f"{key} = {json.dumps(value)}\n"
            for key, value in getattr(config, name).model_dump().items()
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
            read_container_settings(
                args.mounted_root,
                filename=args.filename,
                use_image_defaults=args.action in {"retention", "timeouts"},
            )
            if args.mounted_root is not None
            else None
        )
        if args.action == "timeouts":
            if config is None and args.filename is not None:
                config = parse_container_settings(
                    None, use_image_defaults=True
                )
            print(json.dumps(runtime_timeout_values(config)))
            return 0
        if args.action == "retention":
            values = (
                config.retention
                if config is not None
                else parse_container_settings(
                    None, default_http_port=7777
                ).retention
            )
            print(json.dumps(values.model_dump()))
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
            for name in ("timeouts", "atom_lifecycle", "retention"):
                values[name] = getattr(config, name).model_dump()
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
