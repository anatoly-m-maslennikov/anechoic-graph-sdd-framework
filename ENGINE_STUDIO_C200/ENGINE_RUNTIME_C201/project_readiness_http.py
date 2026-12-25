"""Private C201 readiness bridge for explicitly admitted Project owners."""

import json
from contextlib import contextmanager
from hmac import compare_digest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlsplit


def binding_index(bindings):
    index, tokens = {}, set()
    for owner, token in bindings:
        admission = owner.admission
        key = (str(admission.project_root), admission.scope.instance_id)
        if (
            key in index
            or token in tokens
            or not token.isascii()
            or len(token) < 32
        ):
            raise ValueError(
                "Duplicate Project binding or invalid admission token"
            )
        tokens.add(token)
        index[key] = (owner, f"Bearer {token}".encode("ascii"))
    if not index:
        raise ValueError("No admitted Project bindings")
    return index


def selected_owner(index, query, authorization):
    pairs = parse_qs(query, max_num_fields=2)
    if pairs.keys() != {"root", "instance"} or any(
        len(values) != 1 for values in pairs.values()
    ):
        raise ValueError("Invalid Project selector")
    binding = index.get((pairs["root"][0], pairs["instance"][0]))
    if binding is None or not compare_digest(
        binding[1], authorization.encode("latin-1")
    ):
        return None
    return binding[0]


def resolve(index, path, authorization):
    target = urlsplit(path)
    owner = selected_owner(index, target.query, authorization)
    if target.path != "/project-readiness" or owner is None:
        return 404, {"error": "not_found"}
    return 200, {"ready": owner.readiness is not None}


@contextmanager
def readiness_bridge(bindings, *, tools=None):
    from .tool_dispatch_http import ToolDispatch

    index = binding_index(bindings)
    dispatch = ToolDispatch(tools or {}, index)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            try:
                if urlsplit(self.path).path == "/":
                    status, result = dispatch.catalog(self.path, self.headers)
                else:
                    status, result = resolve(
                        index, self.path, self.headers.get("authorization", "")
                    )
            except ValueError:
                status, result = 400, {"error": "invalid_input"}
            self.send_json(status, result)

        def do_POST(self):
            status, result = dispatch.invoke(
                self.path, self.headers, self.rfile
            )
            self.send_json(status, result)

        def send_json(self, status, result):
            body = json.dumps(result).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            return

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()
