"""Preview a patch for numbered Component folder moves on a Git revision."""

from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from .move_plan import _move, preview


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument(
        "--move", action="append", required=True, metavar="OLD=NEW"
    )
    parser.add_argument("--patch", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    try:
        result, patch = preview(
            args.project_root.resolve(),
            args.revision,
            tuple(map(_move, args.move)),
        )
        with args.patch.open("xb") as output:
            output.write(patch)
        summary = {
            "base": result["base"],
            "moved_files": result["moved_files"],
            "edited_files": len(result["edited_paths"]),
            "review_files": len(result["review_paths"]),
            "patch": str(args.patch.resolve()),
        }
        if args.report:
            with args.report.open("x", encoding="utf-8") as report:
                json.dump({**result, **summary}, report, indent=2)
            summary["report"] = str(args.report.resolve())
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
