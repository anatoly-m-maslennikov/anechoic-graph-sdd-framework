"""Preserve statically known file-relative Python directory anchors."""

import ast
from itertools import accumulate


def _anchor_indices(source):
    for node in ast.walk(ast.parse(source)):
        if (
            isinstance(node, ast.Subscript)
            and isinstance(node.slice, ast.Constant)
            and type(node.slice.value) is int
            and node.slice.value >= 0
            and ast.unparse(node.value) == "Path(__file__).resolve().parents"
        ):
            yield node.slice


def _replacements(source, before, after, moved_directories):
    offsets = (0, *accumulate(map(len, source.splitlines(keepends=True))))
    edits, unresolved = [], False
    for index in _anchor_indices(source):
        if index.value >= len(before.parents):
            unresolved = True
            continue
        ancestor = before.parents[index.value]
        target = moved_directories.get(ancestor, ancestor)
        if target not in after.parents:
            unresolved = True
            continue
        new_index = tuple(after.parents).index(target)
        if new_index != index.value:
            start = offsets[index.lineno - 1] + index.col_offset
            end = offsets[index.end_lineno - 1] + index.end_col_offset
            edits.append((start, end, str(new_index).encode()))
    for start, end, replacement in sorted(edits, reverse=True):
        source = source[:start] + replacement + source[end:]
    return source, unresolved


def adjust_anchors(stage, files, moved_directories):
    edited, review = set(), set()
    for before, after in files.items():
        if before.suffix != ".py":
            continue
        path = stage / before
        if path.resolve() != path:
            continue
        source = path.read_bytes()
        if b"__file__" not in source or b".parents" not in source:
            continue
        try:
            updated, unresolved = _replacements(
                source, before, after, moved_directories
            )
        except SyntaxError, ValueError:
            review.add(before.as_posix())
            continue
        if updated != source:
            path.write_bytes(updated)
            edited.add(before)
        if unresolved:
            review.add(before.as_posix())
    return edited, review
