"""Read Programmatic Beta Behavior Traits from the selected source Atoms."""
import re

from beta_atoms import STUDIO, atoms


FILENAME = re.compile(r".+-(?:SPEC|SWE)-BEHAVIOR_TRAIT--([a-z0-9]+(?:-[a-z0-9]+)*)\.md")


def rule_claim_source(atom, body):
    """Return the Lean claim, or no module for an authored prose rule."""
    head, marker, claim_and_details = body.partition("\n## Claim\n")
    if not marker or re.search(r"^## (?!Summary$)", head, re.M):
        raise ValueError(f"{atom}: expected one Claim section")
    sections = re.split(r"(^## (?:Formal Claim|Details)$)", claim_and_details, maxsplit=1, flags=re.M)
    if len(sections) != 3:
        raise ValueError(f"{atom}: expected Formal Claim or prose Details")
    claim, marker, details = sections
    if not claim.strip() or re.search(r"^(?:## |```|~~~)", claim, re.M):
        raise ValueError(f"{atom}: expected a nonempty prose Claim")
    if marker == "## Formal Claim":
        match = re.fullmatch(r"```lean\n(.+?)\n```", details.strip(), re.S)
        if match is None or not match[1].strip() or re.search(r"^(?:```|~~~)", match[1], re.M):
            raise ValueError(f"{atom}: expected one closed, nonempty Lean block in Formal Claim")
        return match[1] + "\n"
    if marker == "## Details" and details.strip() and not re.search(r"^(?:## |```|~~~)", details, re.M):
        return None
    raise ValueError(f"{atom}: expected Formal Claim or prose Details")


def trait_sources(slug=None, *, drafts=None):
    pattern = slug if slug is not None else "*"
    sources = {}
    names = set()
    candidates = sorted(drafts.glob("*.md")) if drafts is not None else atoms(STUDIO)
    for atom in candidates:
        if not atom.match(f"*-BEHAVIOR_TRAIT--{pattern}.md"):
            continue
        match = FILENAME.fullmatch(atom.name)
        if match is None:
            raise ValueError(f"{atom}: expected a Lean-compatible Trait slug")
        module = "BehaviorTraits/" + match[1].replace("-", "_")
        if module in names:
            raise ValueError(f"{atom}: duplicate Trait module {module}")
        names.add(module)
        body = atom.read_text()
        _, header, claim_body = body.split("---\n", 2)
        if not {"  component: C200", "  template: behavior_trait"} <= set(header.splitlines()):
            raise ValueError(f"{atom}: expected a C200 Behavior Trait")
        code = rule_claim_source(atom, claim_body)
        if code is not None:
            sources[module] = code
    return sources
