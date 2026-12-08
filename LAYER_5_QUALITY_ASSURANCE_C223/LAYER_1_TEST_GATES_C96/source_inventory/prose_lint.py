"""Report prose and terminology findings in the framework checkout."""

import argparse
from collections import Counter
from functools import cache, lru_cache
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tokenize
import tomllib

from . import _prose_extract as extract
from .source_inventory__shared import (
    FRONTEND,
    GENERATED_STATE_PATHSPECS,
    WEB_SUFFIXES,
    repository_paths,
    web_edits,
)


_ROOT = Path(__file__).resolve().parents[3]
_HISTORY = {"09_archived", "archive", "archived"}
_MIRRORS = {"000_ANECHOIC_framework"}
_SUFFIXES = {".md", ".markdown", ".py", ".txt"} | WEB_SUFFIXES
_COMMENT = re.compile(r"^(?:/[/\*]+|<!--)\s*|(?:\*/|-->)$")
_FIXTURES = {
    "fixtures",
    "golden_bugs",
    "node_modules",
    "vendor",
    "prose_vendor",
}


@cache
def _rules():
    base = Path(__file__).parent
    upstream = runpy.run_path(str(base / "prose_vendor/ste-lint.py.txt"))
    terms = tomllib.loads(
        (base / "prose_terms.toml").read_text(encoding="utf-8")
    )
    aliases = {
        variant.casefold(): (term["preferred"], term["source"])
        for term in terms["terms"]
        for variant in term["variants"]
    }
    phrases = "|".join(map(re.escape, sorted(aliases, key=len, reverse=True)))
    pattern = re.compile(r"(?<!\w)(?:" + phrases + r")(?!\w)", re.IGNORECASE)
    return upstream["lint"], upstream["strip_quotes"], pattern, aliases


def analyze(prose):
    lint, strip_quotes, pattern, aliases = _rules()
    result = lint(prose)
    terms = []
    for match in pattern.finditer(strip_quotes(prose)):
        preferred, source = aliases[match[0].casefold()]
        terms.append(
            {"found": match[0], "preferred": preferred, "source": source}
        )
    style = {
        key: count for key, count in result["violations"].items() if count
    }
    long_blocks = sum(
        len(" ".join(block.split())) > 300
        for block in re.split(r"\n\s*\n", strip_quotes(prose))
    )
    if long_blocks:
        style["paragraph(>300chars)"] = long_blocks
    return {"style": style, "terminology": terms}


def _git(root, *args):
    result = subprocess.check_output(["git", *args], cwd=root)
    return {Path(item.decode("utf-8")) for item in result.split(b"\0") if item}


def _changed(root, base):
    if base is None:
        parent = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", "HEAD^"],
            cwd=root,
            capture_output=True,
            check=False,
        )
        base = parent.stdout.decode().strip()
        if not base:
            head = subprocess.run(
                ["git", "rev-parse", "--verify", "--quiet", "HEAD"],
                cwd=root,
                capture_output=True,
                check=False,
            )
            if head.returncode:
                return repository_paths(root, (".",))
            base = head.stdout.decode().strip()
    else:
        base = subprocess.check_output(
            [
                "git",
                "rev-parse",
                "--verify",
                "--end-of-options",
                base + "^{commit}",
            ],
            cwd=root,
            text=True,
        ).strip()
    committed = _git(
        root,
        "diff",
        "-z",
        "--name-only",
        "--diff-filter=ACMRT",
        base,
        "--",
        ".",
        *GENERATED_STATE_PATHSPECS,
    )
    untracked = _git(
        root,
        "ls-files",
        "-z",
        "--others",
        "--exclude-standard",
        "--",
        ".",
        *GENERATED_STATE_PATHSPECS,
    )
    return committed | untracked


def _group(path):
    if set(path.parts) & _MIRRORS:
        return "installed mirror"
    if set(path.parts) & _HISTORY:
        return "archive"
    if any(part.endswith("__tests") for part in path.parts):
        return "test"
    return "first-party"


def _files(root, whole, base):
    inventory = (
        repository_paths(root, (".",)) if whole else _changed(root, base)
    )
    for path in sorted(inventory):
        if (
            path.suffix in _SUFFIXES
            and (path.suffix != ".txt" or not Path(path.stem).suffix)
            and not set(path.parts) & _FIXTURES
            and (whole or _group(path) == "first-party")
            and (root / path).is_file()
            and (root / path).resolve() == root / path
        ):
            yield path


def _svelte_prose(root, paths):
    if not paths:
        return {}
    data = {
        str(path): (root / path).read_text(encoding="utf-8") for path in paths
    }
    result = subprocess.run(
        ["node", str(root / FRONTEND / "scripts/prose-text.ts")],
        input=json.dumps(data),
        encoding="utf-8",
        capture_output=True,
        check=False,
        timeout=60,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip())
    return json.loads(result.stdout)


def _web_prose(root, paths):
    files = [
        {
            "path": path.as_posix(),
            "source": (root / path).read_text(encoding="utf-8"),
        }
        for path in paths
    ]
    edits = web_edits(root, files)
    return {
        path: "\n\n".join(
            _COMMENT.sub("", file["source"][start:end].strip()).strip()
            for start, end, _ in ranges
        )
        for path, file, ranges in zip(paths, files, edits, strict=True)
    }


def _extract(root, path, svelte, web):
    if path.suffix == ".svelte":
        return "\n\n".join((svelte[str(path)], web[path]))
    if path.suffix == ".py":
        with tokenize.open(root / path) as stream:
            return extract.python_prose(stream.read())
    source = (root / path).read_text(encoding="utf-8")
    if path.suffix == ".html":
        return "\n\n".join((extract.html_prose(source), web[path]))
    if path in web:
        return web[path]
    return extract.markdown_prose(source)


def scan(root, *, whole=False, base=None):
    root = root.resolve(strict=True)
    paths = list(_files(root, whole, base))
    svelte = _svelte_prose(
        root, [path for path in paths if path.suffix == ".svelte"]
    )
    web = _web_prose(
        root, [path for path in paths if path.suffix in WEB_SUFFIXES]
    )
    groups = Counter()
    findings = []
    score = lru_cache(maxsize=512)(analyze)
    for path in paths:
        group = _group(path)
        groups[group] += 1
        result = score(_extract(root, path, svelte, web))
        if result["style"] or result["terminology"]:
            findings.append(
                {"path": path.as_posix(), "group": group, **result}
            )
    return {"scanned": dict(groups), "findings": findings}


def check(root, *, whole=False, base=None, output=None):
    try:
        report = scan(root, whole=whole, base=base)
        if output:
            output.write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8"
            )
    except (
        OSError,
        ValueError,
        SyntaxError,
        tokenize.TokenError,
        subprocess.SubprocessError,
    ) as error:
        print(f"Prose lint failed: {error}", file=sys.stderr)
        return 2
    print(f"Prose lint scanned {sum(report['scanned'].values())} files")
    if not output:
        for item in report["findings"]:
            style = ", ".join(
                f"{rule}={count}" for rule, count in item["style"].items()
            )
            print(
                f"{item['path']} [{item['group']}]: {style or 'terminology only'}"
            )
            for term in item["terminology"]:
                print(
                    f"  {term['found']} → {term['preferred']} ({term['source']})"
                )
    return int(bool(report["findings"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=_ROOT)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--all", action="store_true", help="include historical prose"
    )
    group.add_argument(
        "--base", help="compare the current tree with this Git revision"
    )
    parser.add_argument(
        "--json", type=Path, help="write findings to this file"
    )
    args = parser.parse_args()
    return check(
        args.project_root, whole=args.all, base=args.base, output=args.json
    )


if __name__ == "__main__":
    raise SystemExit(main())
