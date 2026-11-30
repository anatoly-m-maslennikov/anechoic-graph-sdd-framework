"""Read statically visible launch commands from source files."""

import ast
import json
import re
import shlex

import yaml

from ._python_launch_args import literal, unsafe


DOCKER_COMMAND = re.compile(
    r"^(?:RUN(?: --\S+)*|ENTRYPOINT|CMD|HEALTHCHECK(?: --\S+)* CMD)\s+"
)


_LAUNCH_CALLS = {
    "run",
    "Popen",
    "call",
    "check_call",
    "check_output",
    "bounded_run",
    "execv",
    "execve",
    "execvp",
    "execvpe",
}


def _python_call_value(node, found, violates):
    value = None
    name = (
        node.func.attr
        if isinstance(node.func, ast.Attribute)
        else getattr(node.func, "id", "")
    )
    if name in _LAUNCH_CALLS:
        value = (
            node.args[1]
            if name.startswith("exec") and len(node.args) > 1
            else node.args[0]
        )
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            found.extend(
                value.lineno + line - 1
                for line in shell_findings(value.value, violates=violates)
            )
    elif (
        violates is unsafe
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "py_compile"
        and name == "compile"
        and len(node.args) == 1
        and not any(
            item.arg == "cfile"
            and not (
                isinstance(item.value, ast.Constant)
                and item.value.value is None
            )
            for item in node.keywords
        )
    ):
        found.append(node.lineno)
    return value


def python_findings(source, *, violates=unsafe):
    tree = ast.parse(source)
    found = []
    for node in ast.walk(tree):
        value = None
        if isinstance(node, ast.Call) and node.args:
            value = _python_call_value(node, found, violates)
        elif isinstance(node, ast.Assign):
            if any(
                isinstance(target, ast.Name)
                and target.id in {"command", "cmd", "argv", "args"}
                for target in node.targets
            ):
                value = node.value
        if isinstance(value, (ast.List, ast.Tuple)) and len(value.elts) > 1:
            tokens = [literal(item) for item in value.elts]
            if violates(tokens):
                found.append(value.lineno)
    return found


def _shell_lines(source, markdown):
    fence, pending = False, ""
    for number, line in enumerate(source.splitlines(), 1):
        stripped = line.strip()
        if markdown and stripped.startswith("```"):
            fence = (
                not fence
                if fence
                else stripped.lower()
                in {"```sh", "```shell", "```bash", "```console"}
            )
            continue
        if markdown and not fence:
            continue
        if stripped.startswith("#") and not stripped.startswith("#!"):
            continue
        if not pending:
            start = number
        pending += stripped.removeprefix("$ ").removeprefix("#!")
        if pending.endswith("\\"):
            pending = pending[:-1] + " "
            continue
        yield start, pending
        pending = ""


def _shell_command_violates(line, check):
    try:
        lexer = shlex.shlex(line, posix=True, punctuation_chars=";&|")
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return False
    start = 0
    for end, token in enumerate([*tokens, ";"]):
        if token and all(character in ";&|" for character in token):
            if check(tokens[start:end]):
                return True
            start = end + 1
    return False


def shell_findings(
    source, markdown=False, docker=False, *, violates=unsafe, build_check=None
):
    found = []
    for number, line in _shell_lines(source, markdown):
        check = violates
        if docker:
            directive = DOCKER_COMMAND.match(line)
            if directive is None:
                continue
            if build_check is not None and line.startswith("RUN "):
                check = build_check
            line = line[directive.end() :]
            if re.match(r'^\[\s*"', line):
                if check(json.loads(line)):
                    found.append(number)
                continue
        if _shell_command_violates(line, check):
            found.append(number)
    return found


def _yaml_command(node, violates):
    line = node.start_mark.line + 1
    if isinstance(node, yaml.ScalarNode):
        offset = line if node.style in {"|", ">"} else line - 1
        return [
            offset + found
            for found in shell_findings(node.value, violates=violates)
        ]
    if isinstance(node, yaml.SequenceNode) and all(
        isinstance(child, yaml.ScalarNode) for child in node.value
    ):
        tokens = [child.value for child in node.value]
        if tokens[:1] == ["CMD-SHELL"]:
            return (
                [line]
                if len(tokens) == 2
                and shell_findings(tokens[1], violates=violates)
                else []
            )
        return [line] if violates(tokens) else []
    return []


def yaml_findings(source, *, violates=unsafe):
    nodes = list(yaml.compose_all(source, Loader=yaml.SafeLoader))
    seen, result = set(), []
    while nodes:
        node = nodes.pop()
        if id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if key.value in ("run", "command", "entrypoint", "test"):
                    result.extend(_yaml_command(value, violates))
                elif isinstance(value, (yaml.MappingNode, yaml.SequenceNode)):
                    nodes.append(value)
        elif isinstance(node, yaml.SequenceNode):
            nodes.extend(node.value)
    return result
