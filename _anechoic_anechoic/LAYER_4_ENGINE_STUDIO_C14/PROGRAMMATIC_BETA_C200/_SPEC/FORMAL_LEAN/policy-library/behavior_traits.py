"""Read Programmatic Beta Behavior Trait sources from their Draft Atoms."""
from pathlib import Path
import re

from formal_delivery import section_bytes


DRAFTS = Path(__file__).resolve().parents[3] / "01_draft"
FILENAME = re.compile(r".+-SPEC-BEHAVIOR_TRAIT--([a-z0-9]+(?:-[a-z0-9]+)*)\.md")


def trait_sources(slug=None):
    pattern = slug if slug is not None else "*"
    sources = {}
    for atom in sorted(DRAFTS.glob(f"*-SPEC-BEHAVIOR_TRAIT--{pattern}.md")):
        match = FILENAME.fullmatch(atom.name)
        if match is None:
            raise ValueError(f"{atom}: expected a Lean-compatible Trait slug")
        module = "BehaviorTraits/" + match[1].replace("-", "_")
        if module in sources:
            raise ValueError(f"{atom}: duplicate Trait module {module}")
        body = atom.read_text()
        _, header, _ = body.split("---\n", 2)
        if not {"  component: C200", "  template: behavior_trait", "  status: draft"} <= set(header.splitlines()):
            raise ValueError(f"{atom}: expected a C200 Behavior Trait Draft")
        sources[module] = section_bytes(atom, "Formal Trait", "lean").decode()
    if not sources:
        raise ValueError("Missing Programmatic Beta Behavior Trait Atoms")
    return sources
