"""Parse Python source imports without executing source code."""

from __future__ import annotations

import ast
import io
import sys
import tokenize

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    ImportSite as ImportSite,
    Source as Source,
)

from .python_forwarding import python_forwarded


class _Imports(ast.NodeVisitor):
    def __init__(self, image_lines: set[int]) -> None:
        self.sites: list[ImportSite] = []
        self.image_lines = image_lines

    def visit_Import(self, node: ast.Import) -> None:
        self.sites.extend(
            ImportSite(
                alias.name,
                None,
                0,
                node.lineno,
                node.col_offset,
                previous_image=node.lineno - 1 in self.image_lines,
            )
            for alias in node.names
        )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self.sites.extend(
            ImportSite(
                node.module or "",
                alias.name,
                node.level,
                node.lineno,
                node.col_offset,
                previous_image=node.lineno - 1 in self.image_lines,
            )
            for alias in node.names
        )
        self.generic_visit(node)


def _parse(
    relative: str, language: str, data: bytes, signature: str
) -> Source:
    if language != "python":
        return Source(language, "unsupported", signature)
    try:
        encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
        text = data.decode(encoding)
        tree = ast.parse(text, filename=relative)
        image_lines = {
            token.start[0]
            for token in tokenize.generate_tokens(io.StringIO(text).readline)
            if token.type == tokenize.COMMENT
            and token.string == "# import-graph: previous-image"
        }
    except (LookupError, SyntaxError, UnicodeError, ValueError) as error:
        print(
            f"import graph: {relative}: parse error: {error}", file=sys.stderr
        )
        return Source(
            language, "parse_error", signature, error_message=str(error)
        )
    visitor = _Imports(image_lines)
    visitor.visit(tree)
    return Source(
        language,
        "parsed",
        signature,
        tuple(visitor.sites),
        forwarded=python_forwarded(tree),
    )
