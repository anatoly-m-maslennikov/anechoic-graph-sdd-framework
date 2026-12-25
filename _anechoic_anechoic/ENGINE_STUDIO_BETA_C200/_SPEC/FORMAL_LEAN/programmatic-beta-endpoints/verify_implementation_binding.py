"""Check the declared C116 route in memory with the repository runtime dependencies."""

import argparse
import asyncio
from importlib import import_module
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import httpx2


ROOT = Path(__file__).resolve().parent
SPEC_ROOT = ROOT.parent / "programmatic-beta-spec"
BINDING = ROOT / "InvokeToolBinding.lean"
PUBLIC_ORIGIN = "http://localhost:8092"
INSTANCE_HEADER = "X-Anechoic-Project-Instance"
INSTANCE = "a" * 64
REQUEST = {
    "instance_id": INSTANCE,
    "name": "query_run",
    "arguments": {"project_root": "/project", "sql": "select 1"},
    "session_id": None,
    "public_base_url": None,
}
PEER_REPLY = {
    "result": {"value": {"rows": [[1]]}, "text": None},
    "project": {"prefix": "AN", "instance_id": INSTANCE},
}


def compile_imports(run_lean, root, source, output, compiled):
    for module in re.findall(r"^import ([\w.]+)\s*$", source.read_text(), re.MULTILINE):
        if module.partition(".")[0] in {"Lean", "Std", "Init"} or module in compiled:
            continue
        relative = Path(*module.split(".")).with_suffix(".lean")
        module_root = ROOT if (ROOT / relative).is_file() else SPEC_ROOT
        compile_imports(run_lean, module_root, module_root / relative, output, compiled)
        compiled.add(module)
    destination = output / source.relative_to(root).with_suffix(".olean")
    destination.parent.mkdir(parents=True, exist_ok=True)
    run_lean(f"--root={root}", "-o", destination, source)


def request_cases(required):
    yield "valid_query_run", REQUEST
    for name in required:
        yield f"missing_{name}", {key: value for key, value in REQUEST.items() if key != name}
    yield "non_object_arguments", {**REQUEST, "arguments": []}
    yield "unknown_body_field", {**REQUEST, "unexpected": True}


async def observe_calls(binding):
    implementation = import_module(binding["module"])
    app = getattr(implementation, binding["factory"])("/unused")
    routes = [
        route for route in app.routes
        if route.path == binding["path"] and binding["method"] in (route.methods or ())
    ]
    if len(routes) != 1 or routes[0].endpoint is not getattr(implementation, binding["handler"]):
        raise ValueError("C116 factory did not register the bound route")

    dispatches = []

    async def peer(request):
        dispatches.append({
            "method": request.method,
            "path": request.url.path,
            "instance_id": request.headers.get(INSTANCE_HEADER),
            "body": json.loads(request.content),
        })
        return httpx2.Response(200, json=PEER_REPLY)

    async with (
        httpx2.AsyncClient(transport=httpx2.MockTransport(peer), base_url="http://workbench") as upstream,
        httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=PUBLIC_ORIGIN) as client,
    ):
        app.state.peer = upstream
        rows = []
        for name, request in request_cases(binding["required"]):
            dispatches.clear()
            body = {key: value for key, value in request.items() if key != "instance_id"}
            instance_id = request.get("instance_id")
            headers = {INSTANCE_HEADER: instance_id} if instance_id is not None else {}
            reply = await client.request(binding["method"], binding["path"], json=body, headers=headers)
            rows.append({
                "case": name,
                "request": request,
                "status": reply.status_code,
                "body": reply.json(),
                "dispatches": len(dispatches),
                "forwarded": dispatches.copy(),
            })
    valid_reply = rows[0]
    if valid_reply["body"] != PEER_REPLY or valid_reply["forwarded"] != [{
        "method": binding["method"],
        "path": binding["path"],
        "instance_id": INSTANCE,
        "body": {
            **{key: value for key, value in REQUEST.items() if key != "instance_id"},
            "public_base_url": f"{PUBLIC_ORIGIN}/",
        },
    }]:
        raise ValueError("The admitted invocation did not deliver the expected request and reply")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    with TemporaryDirectory(prefix="invoke-tool-binding-") as directory:
        scratch = Path(directory)

        def run_lean(*argv):
            result = subprocess.run(
                [args.lean.resolve(), *argv],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                env={**os.environ, "LEAN_PATH": str(scratch)},
            )
            if result.returncode:
                raise RuntimeError(result.stdout)
            return result.stdout

        compile_imports(run_lean, ROOT, BINDING, scratch, set())
        command = (f"--root={ROOT}", "--run", BINDING)
        binding = json.loads(run_lean(*command, "binding"))
        observations = asyncio.run(observe_calls(binding))
        evidence = scratch / "observations.json"
        evidence.write_text(json.dumps(observations))
        verdicts = json.loads(run_lean(*command, "check", evidence))

    report = {"binding": binding, "observations": observations, "lean_verdicts": verdicts}
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    for verdict in verdicts:
        status = "PASS" if verdict["conforms"] else "FAIL"
        print(f"{status} {verdict['case']}")
    return 0 if all(verdict["conforms"] for verdict in verdicts) else 1


if __name__ == "__main__":
    raise SystemExit(main())
