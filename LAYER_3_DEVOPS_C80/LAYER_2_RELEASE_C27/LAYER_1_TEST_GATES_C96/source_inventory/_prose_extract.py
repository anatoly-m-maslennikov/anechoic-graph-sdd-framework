"""Extract authored text from the supported carrier and source formats."""

import ast
from html.parser import HTMLParser
import re
from functools import lru_cache

from markdown_it import MarkdownIt

from .source_inventory__shared import python_comments


_MARKDOWN = MarkdownIt("commonmark").enable("table")
_FRONT_MATTER = re.compile(
    r"\A\ufeff?---[ \t]*\r?\n.*?^(?:---|\.\.\.)[ \t]*(?:\r?\n|\Z)",
    re.DOTALL | re.MULTILINE,
)
_URL = re.compile(r"https?://[^\s<>()]+")
_LABELS = {"aria-label", "aria-description", "title", "alt", "placeholder"}


class _HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "code", "pre", "blockquote"}:
            self.hidden.append(tag)
        if not self.hidden:
            self.parts.extend(
                value for key, value in attrs if key in _LABELS and value
            )

    def handle_endtag(self, tag):
        if self.hidden and tag == self.hidden[-1]:
            self.hidden.pop()

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def html_prose(source):
    parser = _HTMLText()
    parser.feed(source)
    parser.close()
    return "\n\n".join(part for part in parser.parts if part.strip())


def _inline_prose(children):
    parser = _HTMLText()
    autolink = False
    for token in children:
        if token.type == "link_open" and token.info == "auto":
            autolink = True
        elif token.type == "link_close":
            autolink = False
        elif autolink:
            continue
        elif token.type == "html_inline":
            parser.feed(token.content)
        elif token.type == "text":
            parser.handle_data(token.content)
        elif token.type in {"code_inline", "softbreak", "hardbreak"}:
            parser.handle_data(" ↔ " if token.type == "code_inline" else " ")
        elif token.type == "image":
            parser.parts.append(token.content)
    return _URL.sub("", "".join(parser.parts))


def markdown_prose(source):
    return _markdown_body(_FRONT_MATTER.sub("", source, count=1))


@lru_cache(maxsize=512)
def _markdown_body(source):
    blocks = []
    quote_depth = 0
    tokens = _MARKDOWN.parse(source)
    for index, token in enumerate(tokens):
        if token.type == "blockquote_open":
            quote_depth += 1
        elif token.type == "blockquote_close":
            quote_depth -= 1
        elif quote_depth == 0 and token.type == "inline":
            if (
                index
                and tokens[index - 1].type == "heading_open"
                and token.content == "Definition of Done"
            ):
                continue
            blocks.append(_inline_prose(token.children or ()))
    return "\n\n".join(blocks)


def python_prose(source):
    tree = ast.parse(source)
    docstrings = (
        ast.get_docstring(node)
        for node in ast.walk(tree)
        if isinstance(
            node,
            (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
        )
    )
    comments = (
        source[start:end].removeprefix("#").lstrip()
        for start, end in python_comments(source)
    )
    return "\n\n".join(filter(None, (*docstrings, *comments)))
