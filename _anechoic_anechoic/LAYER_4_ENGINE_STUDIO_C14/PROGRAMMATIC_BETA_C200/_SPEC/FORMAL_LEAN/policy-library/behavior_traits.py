"""Read Programmatic Beta Behavior Trait sources from their Draft Atoms."""
from pathlib import Path
import re


DRAFTS = Path(__file__).resolve().parents[3] / "01_draft"
FILENAME = re.compile(r".+-SPEC-BEHAVIOR_TRAIT--([a-z0-9]+(?:-[a-z0-9]+)*)\.md")


def trait_sources(slug=None):
    pattern = slug if slug is not None else "*"
    sources = {}
    marker = "\n## Formal Trait\n\n```lean\n"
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
        if body.count(marker) != 1:
            raise ValueError(f"{atom}: expected one Formal Trait Lean block")
        code, closing, after = body.split(marker, 1)[1].partition("\n```")
        if not closing or after.strip() or not code.strip():
            raise ValueError(f"{atom}: expected a closed, nonempty Lean block at the end of the Atom")
        sources[module] = code + "\n"
    if not sources:
        raise ValueError("Missing Programmatic Beta Behavior Trait Atoms")
    return sources
