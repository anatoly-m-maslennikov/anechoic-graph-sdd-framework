"""Validate, read or create mounted settings for Release and Setup."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("read", "create", "validate"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
        container_settings__pub import (
        CONTAINER_SETTINGS_FILENAME,
        parse_container_settings,
        read_container_settings,
    )  # fmt: skip
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
        settings_carrier__pub import write_settings_carrier  # fmt: skip

    path = args.root / CONTAINER_SETTINGS_FILENAME
    try:
        if args.action == "read":
            config = read_container_settings(args.root)
        else:
            payload = sys.stdin.buffer.read(4097)
            if len(payload) > 4096:
                raise ValueError("Container settings exceed the size limit")
            config = parse_container_settings(
                {"container": json.loads(payload)}
            )
        if args.action == "create":
            if read_container_settings(args.root) is not None:
                raise FileExistsError(path)
            content = "schema_version = 1\n\n[container]\n" + "".join(
                f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
                for key, value in asdict(config).items()
                if value is not None
            )
            write_settings_carrier(
                path,
                content,
                validate=parse_container_settings,
                replace_existing=False,
            )
        print(json.dumps(asdict(config) if config is not None else None))
        return 0
    except FileExistsError as error:
        print(str(error), file=sys.stderr)
        return 3
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
