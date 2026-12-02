"""Extract the reviewed Graph Rule carrier sections."""

from __future__ import annotations

import re

from .check_support import Check
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import unfenced_atx_headings  # fmt: skip


def _line_content(line: str) -> str:
    return line.rstrip("\r\n")


def _support_sections_valid(body: str, closing: int, check: Check) -> bool:
    lines = body.splitlines()
    sections: list[tuple[str, int]] = []
    seen: set[str] = set()
    active = False
    for level, title, index in unfenced_atx_headings(body):
        if index <= closing:
            continue
        if level <= 2:
            active = (
                level == 2
                and title in {"Semantics", "Details"}
                and title not in seen
            )
            if active:
                seen.add(title)
                sections.append((title, index))
            else:
                check.fail(
                    "GRAPH_RULE_BODY",
                    "body",
                    "Only one optional ## Semantics and ## Details section "
                    "may follow the operative block.",
                )
                return False
        elif not active:
            check.fail(
                "GRAPH_RULE_BODY",
                "body",
                "Unsectioned content may not follow the operative block.",
            )
            return False
    return _support_content_valid(lines, closing, sections, check)


def _support_content_valid(lines, closing, sections, check):
    if not sections:
        if any(line.strip() for line in lines[closing + 1 :]):
            check.fail(
                "GRAPH_RULE_BODY",
                "body",
                "Unsectioned content may not follow the operative block.",
            )
            return False
        return True
    if any(line.strip() for line in lines[closing + 1 : sections[0][1]]):
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Only optional ## Semantics or ## Details sections may follow the "
            "operative block.",
        )
        return False
    return True


def _operative_fence(
    lines: list[str], summary_heading: int, check: Check
) -> tuple[int, int] | None:
    fence_pattern = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
    opening = next(
        (
            i
            for i in range(summary_heading + 1, len(lines))
            if fence_pattern.match(_line_content(lines[i]))
        ),
        None,
    )
    if opening is None:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule body requires exactly one fenced yaml block.",
        )
        return None
    opener = fence_pattern.match(_line_content(lines[opening]))
    assert opener is not None
    marker, info = opener[1], opener[2].strip()
    if info != "yaml":
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule operative block must be fenced as yaml.",
        )
        return None
    return _matching_fence(lines, opening, marker, fence_pattern, check)


def _matching_fence(lines, opening, marker, fence_pattern, check):
    closing = next(
        (
            i
            for i in range(opening + 1, len(lines))
            if (match := fence_pattern.match(_line_content(lines[i])))
            and match[1][0] == marker[0]
            and len(match[1]) >= len(marker)
            and not match[2].strip()
        ),
        None,
    )
    if closing is None:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule yaml block must use one matching fence.",
        )
        return None
    return opening, closing


def _carrier_parts(body: str, check: Check) -> tuple[str, str, str] | None:
    lines = body.splitlines(keepends=True)
    starts: list[int] = []
    offset = 0
    for line in lines:
        starts.append(offset)
        offset += len(line)
    summary_heading = next(
        (i for i, line in enumerate(lines) if _line_content(line).strip()),
        None,
    )
    if (
        summary_heading is None
        or _line_content(lines[summary_heading]) != "# Summary"
    ):
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule body must start with literal # Summary.",
        )
        return None
    fence = _operative_fence(lines, summary_heading, check)
    if fence is None:
        return None
    opening, closing = fence
    summary = body[
        starts[summary_heading] + len(lines[summary_heading]) : starts[opening]
    ]
    if not any(line.strip() for line in summary.splitlines()) or any(
        re.match(r"^ {0,3}#{1,6}[ \t]+", line) for line in summary.splitlines()
    ):
        check.fail(
            "GRAPH_RULE_BODY",
            "Summary",
            "Graph Rule Summary must contain prose and no extra sections.",
        )
        return None
    if not _support_sections_valid(body, closing, check):
        return None
    closing_end = starts[closing] + len(lines[closing])
    return (
        summary,
        body[starts[opening] : closing_end],
        body[starts[opening] + len(lines[opening]) : starts[closing]],
    )
