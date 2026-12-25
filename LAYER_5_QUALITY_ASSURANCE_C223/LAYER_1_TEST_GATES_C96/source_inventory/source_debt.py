"""Report a reproducible technical debt index for first-party Python source."""

import ast
import math
import subprocess
import sys
import tokenize
from collections import Counter
from dataclasses import asdict, dataclass
from io import StringIO
from pathlib import Path

from . import source_inventory__shared as sources

_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
_BRANCHES = (ast.If, ast.For, ast.AsyncFor, ast.While)
_NESTS = (*_BRANCHES, ast.Match, ast.Try, ast.TryStar)
_COGNITIVE = (*_BRANCHES, ast.Match, ast.IfExp, ast.ExceptHandler)
_DECISIONS = (*_BRANCHES, ast.IfExp, ast.ExceptHandler, ast.match_case)
_CATEGORIES = (
    "Maintainability",
    "Cognitive",
    "Nesting",
    "Max Cyclomatic",
    "Entropy",
)
_WEIGHTS = (45, 30, 10, 10, 5)


@dataclass(frozen=True)
class FileDebt:
    mi: float
    cognitive: int
    nesting: int
    max_cyclomatic: int
    entropy: float

    def components(self) -> tuple[float, ...]:
        return (
            (100 - self.mi) / 100,
            min(1, self.cognitive / 200),
            _band(self.nesting, 3, 10),
            _band(self.max_cyclomatic, 10, 30),
            _band(self.entropy, 4, 7),
        )


@dataclass(frozen=True)
class DebtReport:
    score: float
    grade: str
    files_analyzed: int
    files_with_debt: int
    avg_mi: float
    total_cognitive: int
    breakdown: tuple[int, ...]


def _band(value: float, low: float, high: float) -> float:
    return min(1, max(0, (value - low) / (high - low)))


def _round(value: float, digits: int = 0) -> float:
    scale = 10**digits
    return math.floor(value * scale + 0.5) / scale


def _elif(node: ast.AST) -> ast.If | None:
    if isinstance(node, ast.If) and len(node.orelse) == 1:
        child = node.orelse[0]
        if isinstance(child, ast.If) and child.col_offset == node.col_offset:
            return child
    return None


def _flow(
    nodes: list[ast.AST], *, function_only=False
) -> tuple[int, int, int]:
    decisions = cognitive = nesting = 0
    stack = [(node, 0, 0, function_only) for node in nodes]
    while stack:
        node, depth, cognitive_depth, inside = stack.pop()
        function = isinstance(node, _FUNCTIONS)
        if function_only and function:
            continue
        if isinstance(node, ast.BoolOp):
            decisions += len(node.values) - 1
            cognitive += len(node.values) - 1
        decisions += isinstance(node, _DECISIONS)
        if isinstance(node, _COGNITIVE):
            cognitive += 1 + cognitive_depth
        nests = isinstance(node, _NESTS)
        nesting = max(nesting, depth + nests)
        elif_node = _elif(node)
        for child in ast.iter_child_nodes(node):
            flat = child is elif_node
            stack.append(
                (
                    child,
                    depth + (nests and not flat),
                    cognitive_depth
                    + ((nests and not flat) or (function and inside)),
                    inside or function,
                )
            )
    return decisions, cognitive, nesting


def _text_metrics(source: str) -> tuple[int, int, float]:
    lines = source.split("\n")
    code_lines = sum(bool(line.strip()) for line in lines)
    comment_lines = 0
    words: Counter[str] = Counter()
    for token in tokenize.generate_tokens(StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            row, col = token.start
            comment_lines += 1
            code_lines -= not lines[row - 1][:col].strip()
        if token.type == tokenize.NAME:
            words[token.string] += 1
        elif token.type in (tokenize.STRING, tokenize.NUMBER):
            words[str(token.type)] += 1
    count = words.total()
    entropy = -sum((n / count) * math.log2(n / count) for n in words.values())
    return code_lines, comment_lines, _round(entropy, 2)


def _maintainability(cyclomatic: float, code: int, comments: int) -> float:
    if not code:
        return 100
    score = (171 - 0.23 * cyclomatic - 16.2 * math.log(code)) * 100 / 171
    return _round(min(100, max(0, score + min(10, 50 * comments / code))), 1)


def measure_python(path: Path, source: str) -> FileDebt:
    tree = ast.parse(source, filename=str(path))
    _, cognitive, nesting = _flow([tree])
    scores = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scores.append(_flow(list(node.body), function_only=True)[0])
        elif isinstance(node, ast.Lambda):
            scores.append(_flow([node.body], function_only=True)[0])
    average = max(1, _round(sum(scores) / len(scores))) if scores else 1
    code, comments, entropy = _text_metrics(source)
    return FileDebt(
        _maintainability(average, code, comments),
        cognitive,
        nesting,
        max(1, max(scores, default=0)),
        entropy,
    )


def summarize(files: list[FileDebt]) -> DebtReport:
    count = len(files)
    if not count:
        return DebtReport(0, "N/A", 0, 0, 100, 0, (0,) * len(_WEIGHTS))
    rows = [file.components() for file in files]
    averages = [sum(column) / count for column in zip(*rows, strict=True)]
    score = _round(
        sum(
            value * weight
            for value, weight in zip(averages, _WEIGHTS, strict=True)
        ),
        2,
    )
    grade = next(
        (
            letter
            for limit, letter in ((15, "A"), (30, "B"), (50, "C"), (70, "D"))
            if score <= limit
        ),
        "F",
    )
    return DebtReport(
        score,
        grade,
        count,
        sum(sum(row) > 0.5 for row in rows),
        _round(sum(file.mi for file in files) / count, 1),
        sum(file.cognitive for file in files),
        tuple(int(_round(value * 100)) for value in averages),
    )


def _inventory(root: Path, *, roots=None) -> tuple[list[Path], str | None]:
    try:
        paths = (
            sources.python_paths(root, roots=roots)
            if roots is not None
            else sources.python_paths(root)
        )
        return list(paths), None
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        return [], f"Static technical debt inventory failed: {error}"


def _scan(root: Path, paths: list[Path]) -> tuple[list[FileDebt], list[str]]:
    files, errors = [], []
    for relative in paths:
        try:
            with tokenize.open(root / relative) as stream:
                files.append(measure_python(relative, stream.read()))
        except (
            OSError,
            SyntaxError,
            ValueError,
            tokenize.TokenError,
        ) as error:
            errors.append(
                f"{relative}: technical debt measurement skipped: {error}"
            )
    return files, errors


def _summary_lines(report: DebtReport, status: str, skipped: int) -> list[str]:
    heading = "Static check: Python technical debt index"
    scope = f"Files analyzed: {report.files_analyzed}; skipped: {skipped}"
    if status == "unavailable":
        return [f"{heading}: unavailable", scope]
    marker = " [partial]" if status == "partial" else ""
    return [
        f"{heading}: {report.score:.2f}/100 ({report.grade}){marker}",
        scope,
        f"Files with debt: {report.files_with_debt}",
        f"Avg MI: {report.avg_mi:g}",
        f"Total cognitive complexity: {report.total_cognitive}",
        "Debt breakdown:",
        *(
            f"  {label}: {value}%"
            for label, value in zip(_CATEGORIES, report.breakdown, strict=True)
        ),
    ]


def check(root: Path, *, record=None, roots=None) -> None:
    root = root.resolve()
    paths, inventory_error = (
        _inventory(root, roots=roots)
        if roots is not None
        else _inventory(root)
    )
    files, errors = _scan(root, paths)
    status = "complete"
    if not files:
        status = "unavailable"
    elif errors:
        status = "partial"
    report = summarize(files)
    stdout = "\n".join(_summary_lines(report, status, len(errors)))
    stderr = "\n".join([inventory_error] if inventory_error else errors)
    print(stdout, flush=True)
    if stderr:
        print(stderr, file=sys.stderr)
    metrics = asdict(report) if files else {"score": None, "files_analyzed": 0}
    if files:
        metrics["breakdown"] = dict(
            zip(_CATEGORIES, report.breakdown, strict=True)
        )
    metrics.update(
        version=1, scope="python", status=status, skipped_files=len(errors)
    )
    if record is not None:
        record(
            "technical_debt",
            "report",
            0,
            stdout=stdout,
            stderr=stderr,
            metrics=metrics,
        )
