"""Inventory direct Python effects and compare two exact revisions with Lean."""
import argparse
import ast
import json
import os
import subprocess
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from behavior_traits import trait_sources

ROOT = Path(__file__).resolve().parent
COPY = {"shutil.copy", "shutil.copy2", "shutil.copyfile", "shutil.copytree"}
PROCESS = {
    "subprocess.Popen", "subprocess.run", "subprocess.call",
    "subprocess.check_call", "subprocess.check_output",
    "asyncio.create_subprocess_exec", "asyncio.create_subprocess_shell",
}


@dataclass(frozen=True)
class Site:
    path: str
    scope: str
    line: int
    column: int
    api: str
    operation: str
    operands: tuple[str | None, ...]
    expression: str
    context: tuple

    def identity(self):
        return (self.path, self.scope, self.api, self.operation, self.operands,
                self.expression, self.context)


def name_parts(node):
    if isinstance(node, ast.Name):
        return (node.id,)
    if isinstance(node, ast.Attribute):
        prefix = name_parts(node.value)
        if prefix:
            return (*prefix, node.attr)
    return ()


def imports(tree):
    """Resolve unconditional module imports conservatively across the file."""
    names = {}
    assigned = Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            assigned[node.id] += 1
        elif isinstance(node, ast.arg):
            assigned[node.arg] += 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) or isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and node.name:
            assigned[node.name] += 1
        elif isinstance(node, ast.MatchMapping) and node.rest:
            assigned[node.rest] += 1
        elif isinstance(node, ast.Import):
            for entry in node.names:
                assigned[entry.asname or entry.name.split(".")[0]] += 1
        elif isinstance(node, ast.ImportFrom):
            for entry in node.names:
                assigned[entry.asname or entry.name] += 1
    if assigned["*"]:
        return {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            for entry in node.names:
                local = entry.asname or entry.name.split(".")[0]
                names[local] = entry.name if entry.asname else local
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            for entry in node.names:
                names[entry.asname or entry.name] = f"{node.module}.{entry.name}"
    resolved = {key: value for key, value in names.items() if assigned[key] == 1}
    if not assigned["open"]:
        resolved["open"] = "builtins.open"
    return resolved


def qualified(node, aliases):
    parts = name_parts(node)
    if parts and parts[0] in aliases:
        return ".".join((aliases[parts[0]], *parts[1:]))
    return None


def argument(call, position, keyword):
    for arg in call.keywords:
        if arg.arg == keyword:
            return arg.value
    if len(call.args) > position and not any(
        isinstance(arg, ast.Starred) for arg in call.args[:position + 1]
    ):
        return call.args[position]
    return None


def literal(node):
    if isinstance(node, ast.Constant) and type(node.value) in (str, int, float, bool, type(None)):
        return json.dumps(node.value, ensure_ascii=True)
    if isinstance(node, (ast.Tuple, ast.List)):
        values = []
        for item in node.elts:
            value = literal(item)
            if value is None:
                return None
            values.append(value)
        return "[" + ",".join(values) + "]"
    return None


def flags(node, aliases):
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return flags(node.left, aliases) | flags(node.right, aliases)
    return {qualified(node, aliases)}


def operands(call, *parameters, extra=()):
    values = tuple(literal(argument(call, index, name)) for index, name in enumerate(parameters))
    if any(isinstance(arg, ast.Starred) for arg in call.args):
        return (*values, None)
    additional = tuple(literal(arg) for arg in call.args[len(parameters):])
    keywords = tuple(
        f"{arg.arg}={value}" if arg.arg is not None and (value := literal(arg.value)) is not None
        else None
        for arg in call.keywords if arg.arg not in parameters and arg.arg not in extra
    )
    return (*values, *additional, *keywords)


def effects(call, api, aliases):
    if api in COPY or api == "os.link":
        operation = "copy_tree" if api == "shutil.copytree" else (
            "link_file" if api == "os.link" else "copy_file"
        )
        yield operation, operands(call, "src", "dst")
    if api in {"builtins.open", "io.open"}:
        mode = argument(call, 1, "mode")
        dynamic = any(arg.arg is None for arg in call.keywords) or any(
            isinstance(arg, ast.Starred) for arg in call.args
        )
        location = (literal(argument(call, 0, "file")),)
        if dynamic or (mode is not None and literal(mode) is None):
            yield "open_file_mode", (*location, None)
        elif isinstance(mode, ast.Constant) and isinstance(mode.value, str):
            if any(flag in mode.value for flag in "wax"):
                yield "create_file", location
            if "w" in mode.value:
                yield "truncate_file", location
            if any(flag in mode.value for flag in "wa+"):
                yield "open_file_for_write", location
    if api == "os.open":
        location = (literal(argument(call, 0, "path")),)
        if any(arg.arg in {"dir_fd", None} for arg in call.keywords):
            location = (*location, None)
        modes = flags(argument(call, 1, "flags"), aliases)
        if None in modes:
            yield "open_file_mode", (*location, None)
        if "os.O_CREAT" in modes:
            yield "create_file", location
        if "os.O_TRUNC" in modes:
            yield "truncate_file", location
        if modes & {"os.O_WRONLY", "os.O_RDWR"}:
            yield "open_file_for_write", location
    if api in PROCESS:
        yield "start_process", operands(call, "args", extra=("timeout",))
        if api in {"subprocess.run", "subprocess.call", "subprocess.check_call",
                   "subprocess.check_output"}:
            for arg in call.keywords:
                if arg.arg == "timeout" and not (
                    isinstance(arg.value, ast.Constant) and arg.value.value is None
                ):
                    yield "process_deadline", (literal(arg.value),)


def scan(path, source):
    tree = ast.parse(source, filename=path)
    aliases = imports(tree)
    sites = []

    def visit(node, scope, context):
        if isinstance(node, ast.Call) and (api := qualified(node.func, aliases)) is not None:
            for operation, arguments in effects(node, api, aliases):
                sites.append(Site(path, scope, node.lineno, node.col_offset + 1,
                                  api, operation, arguments, ast.dump(node), context))
        for field, child in ast.iter_fields(node):
            children = child if isinstance(child, list) else [child]
            child_scope = scope
            child_context = context
            if field == "body" and isinstance(node, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef
            )):
                child_scope = f"{scope}.{node.name}" if scope else node.name
            if isinstance(node, (ast.stmt, ast.ExceptHandler, ast.match_case, ast.IfExp, ast.BoolOp)):
                header = tuple((key, ast.dump(value)) for key, value in ast.iter_fields(node)
                               if isinstance(value, ast.AST))
                child_context = (*context, (type(node).__name__, field, header))
            for item in children:
                if isinstance(item, ast.AST):
                    visit(item, child_scope, child_context)

    visit(tree, "", ())
    return sites


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, "--literal-pathspecs", *args])


def read_revision(repo, revision, paths):
    files = git(repo, "ls-tree", "-r", "--name-only", "-z", revision, "--", *paths)
    paths = [path for path in os.fsdecode(files).split("\0") if path.endswith(".py")]
    sites = []
    for path in paths:
        sites.extend(scan(path, git(repo, "show", f"{revision}:{path}")))
    return paths, sites


def source_binding(site, authority):
    """Use the nearest reviewed region, stopping at a separately bound scope."""
    scope = site.scope
    while True:
        binding = authority.get((site.path, scope))
        if binding is not None:
            if scope == site.scope or binding.get("include_nested", False):
                return scope, binding
            return None, None
        if not scope:
            return None, None
        scope = scope.rpartition(".")[0]


def lean_binding(site, authority):
    _, binding = source_binding(site, authority)
    if binding is None or binding["permissions"] is None:
        return None
    return {"revision": binding["revision"], "declaredEffects": binding["permissions"]}


def check_with_lean(lean, sites, authority):
    rows = [
        {"effect": {"api": site.api, "operation": site.operation, "operands": site.operands},
         "binding": lean_binding(site, authority)}
        for site in sites
    ]
    with TemporaryDirectory(prefix="declared-behavior-") as directory:
        environment = {**os.environ, "LEAN_PATH": directory}
        slug = "match-observable-effects-to-the-contract"
        module = "BehaviorTraits/" + slug.replace("-", "_")
        source = Path(directory) / f"{module}.lean"
        source.parent.mkdir()
        source.write_text(trait_sources(slug)[module])
        subprocess.run([lean, "--root=" + directory, "-DwarningAsError=true", "-o",
                        source.with_suffix(".olean"), source], env=environment, check=True)
        process = subprocess.run(
            [lean, "-DwarningAsError=true", "--run", ROOT / "CheckDeclaredBehavior.lean"],
            env=environment, input=json.dumps(rows), text=True, stdout=subprocess.PIPE,
            check=True,
        )
    try:
        verdicts = json.loads(process.stdout)
    except json.JSONDecodeError as error:
        raise ValueError("Declared-behavior Lean checker returned invalid JSON") from error
    if len(verdicts) != len(sites) or set(verdicts) - {
        "allowed", "undeclared", "unresolved_operands", "unbound"
    }:
        raise ValueError("Unexpected Lean verdicts")
    return verdicts


def load_authority(path):
    if path is None:
        return {}, None
    source = path.read_bytes()
    try:
        bindings = json.loads(source)
    except (UnicodeError, ValueError) as error:
        raise ValueError(f"Invalid declared-behavior binding file: {path}") from error
    index = {}
    for row in bindings:
        key = (row["path"], row["scope"])
        if key in index or not isinstance(row["revision"], str) or not row["revision"].strip():
            raise ValueError(f"Expected one explicit authority binding for {key}")
        include_nested = row.get("include_nested", False)
        permissions = row["permissions"]
        if type(include_nested) is not bool or (permissions is not None and not isinstance(permissions, list)):
            raise ValueError(f"Invalid source-region binding for {key}")
        index[key] = {"revision": row["revision"], "permissions": permissions,
                      "include_nested": include_nested}
    return index, sha256(source).hexdigest()


def compare(sites, baseline, verdicts, authority):
    remaining = Counter(site.identity() for site in baseline)
    rows = []
    for site, verdict in zip(sites, verdicts, strict=True):
        identity = site.identity()
        inherited = remaining[identity] > 0
        if inherited:
            remaining[identity] -= 1
        binding_scope, binding = source_binding(site, authority)
        rows.append({
            **asdict(site), "verdict": verdict, "inherited": inherited,
            "authority_revision": binding["revision"] if binding else None,
            "binding_scope": binding_scope,
        })
    return rows


def verdict_status(rows, *, require_declared, has_baseline):
    if require_declared:
        if any(row["verdict"] == "undeclared" for row in rows):
            return 1
        if not rows or any(row["verdict"] != "allowed" for row in rows):
            return 2
        return 0
    return int(has_baseline and any(
        not row["inherited"] and row["verdict"] != "allowed" for row in rows
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument("--scope", action="append", required=True)
    parser.add_argument("--base")
    parser.add_argument("--candidate", default="HEAD")
    parser.add_argument("--authority", type=Path)
    parser.add_argument("--require-declared", action="store_true",
                        help="Require declarations for all recognized effects, including inherited sites.")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    def resolve(ref):
        return git(args.repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").decode().strip()

    base = resolve(args.base) if args.base else None
    candidate = resolve(args.candidate)
    authority, authority_sha = load_authority(args.authority)
    paths, sites = read_revision(args.repo, candidate, args.scope)
    prior_paths, baseline = read_revision(args.repo, base, args.scope) if base else ([], [])
    if not paths and not prior_paths:
        parser.error("scope matched no tracked Python files in either revision")
    verdicts = check_with_lean(args.lean.resolve(), sites, authority)
    rows = compare(sites, baseline, verdicts, authority)
    args.report.write_text(json.dumps({
        "base": base, "candidate": candidate, "scope": args.scope,
        "authority_sha256": authority_sha, "candidate_files": paths, "baseline_files": prior_paths,
        "require_declared": args.require_declared,
        "coverage": "recognized direct Python source sites only; reachability and other effects unverified",
        "findings": rows,
    }, indent=2) + "\n")
    return verdict_status(rows, require_declared=args.require_declared, has_baseline=base is not None)


if __name__ == "__main__":
    raise SystemExit(main())
