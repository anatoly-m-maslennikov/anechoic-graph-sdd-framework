"""Select Programmatic Beta source Atoms by their declared lifecycle status."""
import os
import re
import sys
from pathlib import Path


STUDIO = Path(__file__).resolve().parents[3]
STATUS = re.compile(r"^  status: ([a-z_]+)$", re.MULTILINE | re.IGNORECASE)
ATOM_ID = re.compile(r"^(AN-S-\d+)(?:@\d+-draft)?-", re.ASCII)


def include_drafts():
    return os.environ.get("ANECHOIC_BETA_INCLUDE_DRAFTS") == "1"


def status(path):
    source = path.read_text()
    header, closing, _ = source.partition("\n---\n")
    matches = STATUS.findall(header) if closing and header.startswith("---\n") else []
    return matches[0].lower() if len(matches) == 1 else None


def selected(path):
    revision_status = status(path)
    return revision_status == "active" or (include_drafts() and revision_status == "draft")


def atoms(root=STUDIO):
    return sorted(path for path in root.rglob("AN-S-*.md")
                  if not {"02_ready", "09_archived"}.intersection(path.relative_to(root).parts)
                  and selected(path))


def by_id(root, identifiers, *, required=True):
    matches = {identifier: [] for identifier in identifiers}
    for path in atoms(root):
        name = ATOM_ID.match(path.name)
        if name and name[1] in matches:
            matches[name[1]].append(path)
    for identifier, paths in matches.items():
        if len(paths) > 1 or (required and not paths):
            raise ValueError(f"{identifier}: expected one selected Beta Spec, found {len(paths)}")
    return [path for paths in matches.values() for path in paths]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for path in by_id(root, sys.argv[2:]):
        print(path)
