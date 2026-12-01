"""Run a Studio canary for the Release Test Gate."""

import json
from pathlib import Path
import sys


def _run(request, report):
    operation = request["operation"]
    if operation == "dev-canary":
        from .dev_canary import run_dev_canary

        return run_dev_canary(
            Path(request["source"]),
            Path(request["project"]),
            request["selection"],
            request["run_id"],
            report,
            context=request["context"],
        )
    if operation != "canary":
        raise ValueError(f"unknown Studio check: {operation}")
    from ._release_canary import verify_candidate_image

    dev_report = request["dev_report"]
    options = (
        {"dev_report": tuple(map(Path, dev_report))} if dev_report else {}
    )
    report["canary_endpoint"] = verify_candidate_image(
        Path(request["project"]),
        Path(request["package"]),
        request["image"],
        run_id=request["run_id"],
        selection=request["selection"],
        skip_archives=request["skip_archives"],
        **options,
    )
    report["atom_loader"] = "rust"
    return 0


def main():
    request_path, reply_path = map(Path, sys.argv[1:])
    report = {}
    try:
        status = _run(json.loads(request_path.read_text()), report)
    except Exception as error:
        report["error"] = "\n".join(
            (str(error), *getattr(error, "__notes__", ()))
        )
        status = 1
    with reply_path.open("x", encoding="utf-8") as stream:
        json.dump({"status": status, "report": report}, stream)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
