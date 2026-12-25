"""Read one authored Summary from a Markdown carrier."""

import re

from markdown_it import MarkdownIt


_MARKDOWN = MarkdownIt("commonmark")


def summary_heading_end(content):
    tokens = _MARKDOWN.parse(content)
    headings = [
        token.map[1]
        for index, token in enumerate(tokens)
        if token.type == "heading_open"
        and token.level == 0
        and token.tag in {"h1", "h2"}
        and tokens[index + 1].content == "Summary"
    ]
    if len(headings) > 1:
        raise ValueError("A carrier requires one Summary section")
    return headings[0] if headings else None


def summary_line(content, *, required=True):
    start = summary_heading_end(content)
    if start is not None:
        for line in content.splitlines()[start:]:
            if line.strip():
                if not re.match(r"^[ \t]*#", line):
                    return line.strip()
                break
    if required:
        raise ValueError("A carrier requires a nonempty Summary")
    return None
