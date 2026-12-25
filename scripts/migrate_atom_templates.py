"""Plan an offline, Git-checkpointed migration to a C213 effective Model export."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, NamedTuple

LOADER = "ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
parse_carrier_syntax = importlib.import_module(
    f"{LOADER}._carrier_syntax"
).parse_carrier_syntax

ATOM = re.compile(r"[A-Z][A-Z0-9]*-[STCP]-[0-9]+(?=@|-|\.md$)")
ARCHIVES = {"09_archived", "099_archived", "999_archive", "999_archived", "99_archived"}
EXCLUDED = ARCHIVES | {
    "000_ANECHOIC_framework",
    "migration",
    "_migration",
    "journal",
    "_journal",
}
HEADER = re.compile(rb"\A---\r?\n.*?\r?\n---\r?\n", re.DOTALL)
HEADING = re.compile(r"( {0,3}##[ \t]+)(.*?)([ \t]+#+)?[ \t]*(\r?\n)?$")
FENCE = re.compile(r" {0,3}(`{3,}(?!`)|~{3,}(?!~))(.*)")
SCOPES = {
    "SPEC": {"model", "project"},
    "TKT": {"ticket"},
    "PROJECT_CONFIG": {"model", "project_config"},
}


class Section(NamedTuple):
    line: int
    heading: str
    prose: list[str]
    fences: list[tuple[str, str]]


class Change(NamedTuple):
    source: Path
    destination: Path
    before: bytes
    after: bytes


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sections(lines: list[str]) -> list[Section]:
    result: list[Section] = []
    current = Section(-1, "", [], [])
    mark = info = ""
    code: list[str] = []
    for i, line in enumerate(lines):
        fence = FENCE.fullmatch(line.rstrip("\r\n"))
        if mark:
            if (
                fence
                and fence[1][0] == mark[0]
                and len(fence[1]) >= len(mark)
                and not fence[2].strip()
            ):
                current.fences.append((info, "".join(code)))
                mark = ""
                code.clear()
            else:
                code.append(line)
        elif fence and (fence[1][0] != "`" or "`" not in fence[2]):
            mark, info = fence[1], fence[2].strip()
        elif heading := HEADING.fullmatch(line):
            result.append(current)
            current = Section(i, heading[2].strip(), [], [])
        elif (
            line.rstrip("\r\n").lstrip(" ") == "##"
            and len(line) - len(line.lstrip(" ")) <= 3
        ):
            result.append(current)
            current = Section(i, "", [], [])
        else:
            current.prose.append(line)
    if mark:
        raise ValueError("unterminated code fence")
    result.append(current)
    return result


def load_catalog(raw: bytes) -> dict[str, dict[str, Any]]:
    try:
        templates = json.loads(raw)["templates"]
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("expected a C213 Model JSON export with templates") from error
    if not isinstance(templates, list):
        raise TypeError("expected a list of C213 templates")
    result = {}
    for row in templates:
        ident = row["id"]
        if ident in result or not isinstance(ident, str):
            raise ValueError(f"invalid or duplicate template ID: {ident!r}")
        if row["scope"] not in set().union(*SCOPES.values()):
            raise ValueError(f"unknown template scope: {ident}")
        for layout in [row["sections"], *row.get("section_alternatives", [])]:
            if not isinstance(layout, list) or not all(
                isinstance(h, str) and h for h in layout
            ):
                raise ValueError(f"invalid section layout: {ident}")
            if "Summary" in layout or len(layout) != len(set(layout)):
                raise ValueError(f"duplicate section in layout: {ident}")
        result[ident] = row
    if not result:
        raise ValueError("empty Model template catalog")
    return result


def align_body(
    body: bytes, template: dict[str, Any], status: str, *, repair: bool
) -> bytes:
    lines = body.decode("utf-8").splitlines(keepends=True)
    parsed = sections(lines)
    expected = [template["sections"], *template.get("section_alternatives", [])]
    candidates: list[list[str]] = []
    for layout in expected:
        targets = ["Summary", *layout]
        names = []
        for section in parsed[1:]:
            heading = section.heading
            matches = [t for t in targets if t == heading]
            if repair and not matches:
                key = " ".join(heading.split()).casefold()
                if key == "formal manifest":
                    key = "formal declaration"
                matches = [t for t in targets if t.casefold() == key]
            if len(matches) != 1:
                break
            names.append(matches[0])
        else:
            required = set(layout) | ({"Summary"} if status != "draft" else set())
            if (
                len(set(names)) == len(names)
                and required <= set(names)
                and names not in candidates
            ):
                candidates.append(names)
    if len(candidates) != 1:
        observed = [s.heading for s in parsed[1:]]
        raise ValueError(
            f"sections {observed!r} do not uniquely match {expected!r} (plus Summary)"
        )
    names = candidates[0]
    language = template.get("formal_language", "lean")
    for section, name in zip(parsed[1:], names, strict=True):
        prose = any(line.strip() for line in section.prose)
        if name == "Summary" and status != "draft" and not prose:
            raise ValueError("Summary must contain prose")
        if (name == "Claim" or name == "Details" and "Claim" in names) and (
            not prose or section.fences
        ):
            raise ValueError(f"{name} must contain prose only")
        if name.startswith("Formal "):
            tag = template.get("formal_section_languages", {}).get(name, language)
            if [f[0] for f in section.fences] != [tag]:
                raise ValueError(f"{name} needs exactly one fenced {tag} block")
            if name == "Formal Claim" and (prose or not section.fences[0][1].strip()):
                raise ValueError("Formal Claim must contain a nonempty Lean block only")
        if section.heading != name:
            match = HEADING.fullmatch(lines[section.line])
            if match is None:
                raise ValueError("can't safely rewrite this heading")
            lines[section.line] = match[1] + name + (match[3] or "") + (match[4] or "")
    return "".join(lines).encode("utf-8")


def metadata(raw: bytes, path: Path) -> dict[str, Any]:
    return parse_carrier_syntax(raw, path)[3]


def status_of(header: dict[str, Any]) -> str:
    value = header.get("state", {}).get("status")
    if not isinstance(value, str):
        raise TypeError("no recognized state.status; migrate the carrier header first")
    return value.casefold()


def normalize_template(
    raw: bytes, path: Path, header: dict[str, Any], catalog: dict[str, dict[str, Any]]
) -> tuple[bytes, dict[str, Any]]:
    context = header.get("context", {})
    old = context.get("template")
    if not isinstance(old, str) or old in catalog:
        return raw, header
    canonical = re.sub(r"[ -]+", "_", old.casefold())
    if canonical not in catalog or not re.fullmatch(r"[a-z][a-z0-9_]*", canonical):
        return raw, header
    boundary = HEADER.match(raw)
    if boundary is None:
        return raw, header
    quoted = re.escape(old.encode("utf-8"))
    field = re.compile(
        rb"(?m)^( +template:[ \t]+)(['\"]?)"
        + quoted
        + rb"\2(?=[ \t]*(?:#[^\r\n]*)?\r?$)"
    )
    prefix = raw[: boundary.end()]
    if len(list(field.finditer(prefix))) != 1:
        return raw, header
    prefix = field.sub(lambda m: m[1] + m[2] + canonical.encode() + m[2], prefix)
    revised = prefix + raw[boundary.end() :]
    expected = {**header, "context": {**context, "template": canonical}}
    if metadata(revised, path) != expected:
        raise ValueError("template spelling change would affect other Header fields")
    return revised, expected


def validate(
    raw: bytes,
    path: Path,
    header: dict[str, Any],
    catalog: dict[str, dict[str, Any]],
    *,
    repair: bool,
) -> bytes:
    ident = header.get("atom_id")
    match = ATOM.match(path.name)
    state = header["state"]
    status = status_of(header)
    if (
        not match
        or ident != match[0]
        or type(state.get("version")) is not int
        or state["version"] < 1
    ):
        raise ValueError(
            "filename and native Header must identify the same exact revision"
        )
    if status == "archived":
        raise ValueError("archived revisions cannot be migration targets")
    template = header.get("context", {}).get("template")
    row = catalog.get(template) if isinstance(template, str) else None
    family = header.get("atom_family")
    if (
        not isinstance(family, str)
        or row is None
        or row["scope"] not in SCOPES.get(family, set())
    ):
        raise ValueError(
            f"template {template!r} isn't canonical for this family; supply a reviewed replacement"
        )
    boundary = HEADER.match(raw)
    if boundary is None:
        raise ValueError("unrecognized YAML boundary")
    return raw[: boundary.end()] + align_body(
        raw[boundary.end() :], row, status, repair=repair
    )


def carriers(root: Path, control: Path):
    def raise_walk_error(error: OSError) -> None:
        raise error

    for path in sorted(root.glob("*.md")):
        if ATOM.match(path.name):
            yield path
    for directory, dirs, files in os.walk(control, onerror=raise_walk_error):
        dirs[:] = sorted(
            d
            for d in dirs
            if d not in EXCLUDED
            and (
                not d.startswith(".")
                or (Path(directory) == control and d == ".anechoic_anechoic")
            )
        )
        for name in dirs:
            if (Path(directory) / name).is_symlink():
                raise ValueError(
                    f"symlinked control subdirectory: {Path(directory) / name}"
                )
        for name in sorted(files):
            if name.endswith(".md") and ATOM.match(name):
                yield Path(directory) / name


def replacement(
    raw: bytes,
    path: Path,
    header: dict[str, Any],
    entry: dict[str, Any],
    review_dir: Path,
) -> tuple[Path, bytes]:
    if entry["before"] != digest(raw):
        raise ValueError("reviewed replacement was prepared for different source bytes")
    target = (review_dir / entry["file"]).resolve(strict=True)
    if not target.is_relative_to(review_dir):
        raise ValueError("replacement file escapes the review directory")
    name = entry.get("name", path.name)
    if Path(name).name != name or not name.endswith(".md"):
        raise ValueError("replacement name must be a sibling Markdown filename")
    destination = path.with_name(name)
    if destination != path and (
        os.path.lexists(destination) or os.path.lexists(path.with_suffix(""))
    ):
        raise ValueError("rename would collide or leave a companion behind")
    revised = target.read_bytes()
    new_header = metadata(revised, destination)
    for item in (header, new_header):
        if not isinstance(item.get("context"), dict):
            raise TypeError("replacement requires a native context mapping")
    old_context, new_context = header["context"], new_header["context"]
    normalized = {**new_header, "context": {**new_context}}
    if "template" in old_context:
        normalized["context"]["template"] = old_context["template"]
    else:
        normalized["context"].pop("template", None)
    if normalized != header:
        raise ValueError(
            "replacement would change Header fields other than context.template"
        )
    old_prefix = path.stem.split("--", 1)[0]
    new_prefix = destination.stem.split("--", 1)[0]
    revision = re.compile(r"@[0-9]+(?:-draft)?(?=-|$)")
    old_marker, new_marker = revision.search(old_prefix), revision.search(new_prefix)
    if (old_marker[0] if old_marker else "") != (new_marker[0] if new_marker else ""):
        raise ValueError("replacement would change the filename revision marker")
    return destination, revised


def plan(
    root: Path, control: Path, model: bytes, overrides: dict[str, Any], review_dir: Path
):
    catalog = load_catalog(model)
    report: dict[str, Any] = {
        "model_sha256": digest(model),
        "archived_by_status": [],
        "changes": [],
        "blocked": {},
        "blocked_source_sha256": {},
        "current": 0,
    }
    changes: list[Change] = []
    seen: dict[tuple[str, int, bool], str] = {}
    destinations: set[str] = set()
    unmatched = set(overrides)
    for path in carriers(root, control):
        rel = path.relative_to(root).as_posix()
        raw = None
        try:
            if not stat.S_ISREG(path.lstat().st_mode):
                raise ValueError("not a regular carrier file")
            raw = path.read_bytes()
            header = metadata(raw, path)
            status = status_of(header)
            if status == "archived":
                report["archived_by_status"].append(rel)
                if rel in overrides:
                    raise ValueError("replacement targets an archived revision")
                continue
            ref = (header["atom_id"], header["state"]["version"], status == "draft")
            if ref in seen:
                raise ValueError(f"duplicate exact revision (also {seen[ref]})")
            seen[ref] = rel
            destination = path
            if rel in overrides:
                unmatched.remove(rel)
                destination, revised = replacement(
                    raw, path, header, overrides[rel], review_dir
                )
                after = validate(
                    revised,
                    destination,
                    metadata(revised, destination),
                    catalog,
                    repair=False,
                )
            else:
                revised, normalized = normalize_template(raw, path, header, catalog)
                after = validate(revised, path, normalized, catalog, repair=True)
            dest = destination.relative_to(root).as_posix()
            if dest.casefold() in destinations:
                raise ValueError(f"colliding destination {dest}")
            destinations.add(dest.casefold())
            if after != raw or destination != path:
                changes.append(Change(path, destination, raw, after))
                report["changes"].append(
                    {
                        "path": rel,
                        "destination": dest,
                        "before": digest(raw),
                        "after": digest(after),
                    }
                )
            else:
                report["current"] += 1
        except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
            report["blocked"][rel] = str(error)
            if raw is not None:
                report["blocked_source_sha256"][rel] = digest(raw)
    for rel in sorted(unmatched):
        report["blocked"].setdefault(
            rel, "reviewed replacement does not target an admitted carrier"
        )
    return report, changes


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args])


def apply(root: Path, control: Path, changes: list[Change]) -> None:
    if (
        Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").rstrip())).resolve()
        != root
    ):
        raise ValueError("--project-root must be the Git checkout root")
    scope = [control.relative_to(root).as_posix(), ":(top,glob)*.md"]
    if git(root, "status", "--porcelain=v1", "--untracked-files=all", "--", *scope):
        raise ValueError(
            "commit existing changes to the control tree and root Markdown before applying"
        )
    for change in changes:
        rel = change.source.relative_to(root).as_posix()
        if (
            git(root, "show", f"HEAD:{rel}") != change.before
            or change.source.read_bytes() != change.before
        ):
            raise ValueError(f"source differs from committed bytes: {rel}")
    # Per-file atomic write, not a transaction. No recovery copies or rollback.
    for change in changes:
        if change.source.is_symlink() or change.source.read_bytes() != change.before:
            raise ValueError(f"source changed during apply: {change.source}")
        with NamedTemporaryFile(dir=change.source.parent, delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(change.after)
                output.flush()
                os.fchmod(output.fileno(), stat.S_IMODE(change.source.stat().st_mode))
                if change.destination != change.source:
                    os.link(
                        temporary, change.destination
                    )  # refuse to overwrite any destination
                    change.source.unlink()
                else:
                    os.replace(temporary, change.source)
            finally:
                temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--control-root", type=Path, default=Path("_anechoic_anechoic"))
    parser.add_argument(
        "--model", type=Path, required=True, help="effective C213 Model tree JSON"
    )
    parser.add_argument(
        "--replacements", type=Path, help="reviewed replacement manifest JSON"
    )
    parser.add_argument(
        "--diff", action="store_true", help="print proposed changes to stderr"
    )
    parser.add_argument(
        "--apply",
        metavar="PLAN_SHA256",
        help="apply this exact reviewed, blocker-free plan",
    )
    args = parser.parse_args()
    try:
        root = args.project_root.resolve(strict=True)
        control = root / args.control_root
        if (
            not control.is_dir()
            or control.resolve() != control
            or control == root
            or not control.is_relative_to(root)
        ):
            raise ValueError("control root must be a real subdirectory of the Project")
        review = args.replacements.resolve(strict=True) if args.replacements else None
        overrides = json.loads(review.read_bytes()) if review else {}
        if not isinstance(overrides, dict):
            raise TypeError(
                "replacement manifest must be a JSON object keyed by Project-relative path"
            )
        report, changes = plan(
            root,
            control,
            args.model.read_bytes(),
            overrides,
            review.parent if review else root,
        )
        report["head"] = git(root, "rev-parse", "HEAD").decode().strip()
        report["control_root"] = control.relative_to(root).as_posix()
        report["plan_sha256"] = digest(json.dumps(report, sort_keys=True).encode())
        print(json.dumps(report, indent=2, sort_keys=True))
        if args.diff:
            for change in changes:
                sys.stderr.writelines(
                    difflib.unified_diff(
                        change.before.decode().splitlines(keepends=True),
                        change.after.decode().splitlines(keepends=True),
                        fromfile=str(change.source.relative_to(root)),
                        tofile=str(change.destination.relative_to(root)),
                    )
                )
        if report["blocked"]:
            print(
                f"{len(report['blocked'])} blockers; no files written", file=sys.stderr
            )
            return 2
        if args.apply is not None:
            if args.apply != report["plan_sha256"]:
                raise ValueError("plan changed; preview and review again")
            apply(root, control, changes)
            print(
                f"Applied {len(changes)} changes; review and commit with Git",
                file=sys.stderr,
            )
        return 0
    except (
        OSError,
        KeyError,
        TypeError,
        ValueError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"Migration stopped: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
