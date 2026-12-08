"""Pair recognized failure patterns with cases that lose the obligation."""

import ast
from textwrap import dedent

import pytest

from LAYER_1_TEST_GATES_C96.failure_delivery import (
    failure_delivery__shared as delivery,
)
from LAYER_1_TEST_GATES_C96.failure_paths import (
    hidden_failures__shared as gate,
)


def rules(source):
    return {
        rule
        for _, _, rule, _, _ in gate.source_findings(ast.parse(dedent(source)))
    }


_REFUSAL = """
from starlette.responses import JSONResponse

def invoke():
    try:
        return operation()
    except ValueError:
        return JSONResponse({"error": "invalid input"}, status_code=422)
"""


@pytest.mark.parametrize(
    "change",
    [
        ("status_code=422", "status_code=200"),
        ('"invalid input"', '""'),
        ('{"error": "invalid input"}', '{"error": "declined", "error": None}'),
        ("def invoke():", "def invoke(JSONResponse):"),
    ],
)
def test_http_refusal_retains_unknown_or_successful_responses_in_review(
    change,
):
    assert not rules(_REFUSAL)
    assert rules(_REFUSAL.replace(*change)) == {
        "alternate_return_after_exception"
    }


_NONEMPTY = """
import errno
import os as filesystem

def prune(fd, name):
    try:
        filesystem.rmdir(name, dir_fd=fd)
    except OSError as error:
        if error.errno != errno.ENOTEMPTY:
            raise
        return 0
    return 1
"""


@pytest.mark.parametrize(
    "change",
    [
        ("errno.ENOTEMPTY", "errno.EACCES"),
        ("filesystem.rmdir", "filesystem.unlink"),
        ("raise\n", "pass\n"),
        ("def prune(fd, name):", "def prune(fd, name, OSError):"),
    ],
)
def test_only_verified_nonempty_removal_is_expected(change):
    assert not rules(_NONEMPTY)
    assert rules(_NONEMPTY.replace(*change)) == {"fallback_after_exception"}


_MKDIR = """
import os

def ensure(fd, names):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    for name in names:
        try:
            os.mkdir(name, dir_fd=fd)
        except FileExistsError:
            pass
        child = os.open(name, flags, dir_fd=fd)
"""


@pytest.mark.parametrize(
    "change",
    [
        (" | os.O_NOFOLLOW", ""),
        ("os.open(name, flags", "os.open(other, flags"),
        ("os.open(name, flags, dir_fd=fd)", "os.open(name, flags)"),
        ("except FileExistsError:", "except OSError:"),
        (
            "        child = os.open",
            "        finally:\n            fd = other\n        child = os.open",
        ),
        ("os.mkdir(name, dir_fd=fd)", "os.mkdir(name, **settings)"),
    ],
)
def test_mkdir_requires_same_path_and_safe_next_open(change):
    assert not rules(_MKDIR)
    assert rules(_MKDIR.replace(*change)) == {"empty_handler"}


_SHUTDOWN = """
from subprocess import Popen, TimeoutExpired

def shutdown(command):
    child = Popen(command)
    try:
        return child.wait(timeout=1)
    except TimeoutExpired:
        child.kill()
        return child.wait(timeout=1)
"""


@pytest.mark.parametrize(
    "change",
    [
        ("child = Popen(command)", "child = factory(command)"),
        ("child.kill()", "other.kill()"),
        ("child.kill()", "child = Popen(command)"),
        ("except TimeoutExpired:", "except Exception:"),
    ],
)
def test_subprocess_cleanup_requires_the_same_resolved_process(change):
    assert not rules(_SHUTDOWN)
    assert rules(_SHUTDOWN.replace(*change)) == {"retry_after_exception"}


_PARSE = """
from ast import literal_eval
from json import JSONDecodeError, loads

def recognize():
    try:
        return loads("(1, 2)")
    except JSONDecodeError:
        return literal_eval("(1, 2)")
"""


@pytest.mark.parametrize(
    "change",
    [
        ('literal_eval("(1, 2)")', 'literal_eval("(3, 4)")'),
        ("def recognize():", "def recognize(literal_eval):"),
        ("return literal_eval", "write(); return literal_eval"),
        ("except JSONDecodeError:", "except Exception:"),
    ],
)
def test_unknown_parser_or_different_input_remains_visible(change):
    assert rules(_PARSE) == {"parser_alternative"}
    assert rules(_PARSE.replace(*change)) == {
        "alternate_return_after_exception"
    }


def test_replayed_assignment_and_new_operation():
    replay = """
    def execute(resource):
        try:
            result = write(resource, strict=True)
            return result
        except Conflict:
            outcome = write(resource, strict=False)
            return outcome
    """
    assert rules(replay) == {"retry_after_exception"}
    assert not rules(
        replay.replace("write(resource, strict=False)", "reject(resource)")
    )
    assert not rules(
        replay.replace("write(resource, strict=False)", "write(other)")
    )


def test_diagnostic_consumer_identifies_the_same_original_input():
    code = """
    def filter_lines(lines):
        output = []
        for line in lines:
            if parse(line) is not None:
                emit_parsed(line)
            else:
                output.append(line)
        return output
    """
    sites = list(
        delivery.fallback_consumers.sites("parser.py", ast.parse(dedent(code)))
    )
    assert len(sites) == 1
    assert sites[0][3] == {"parse"}
    assert "original input" in sites[0][2]
    changed = code.replace(
        "output.append(line)", 'output.append("unavailable")'
    )
    assert not list(
        delivery.fallback_consumers.sites(
            "parser.py", ast.parse(dedent(changed))
        )
    )
