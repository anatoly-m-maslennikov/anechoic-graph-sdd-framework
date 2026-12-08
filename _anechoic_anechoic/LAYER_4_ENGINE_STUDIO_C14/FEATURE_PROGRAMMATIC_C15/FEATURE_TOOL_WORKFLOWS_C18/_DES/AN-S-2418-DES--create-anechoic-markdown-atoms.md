---
atom_family: SPEC
atom_id: AN-S-2418
concern:
  subject: "Atom"
  path: "Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts"
  relation: "is_contained_by"
container:
  component: C18
tier: 3
context:
  viewpoint: DES
state:
  status: active
  version: 32
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Create ANECHOIC Markdown Atoms

## Scope

ATOM_CREATE admission and creation of complete new Markdown Atom Carriers within configured Project control-root Content Role locations.

## Claim

### Prose Claim

the ATOM_CREATE Tool **must** provide admission **and** creation of complete new Markdown Atom Carriers within configured Project control-root Content Role locations:

- accept one explicit logical CreateAtom request with complete admitted Atom content and owning Scope Unit; the Workflow decides admitted identity, metadata, initial Revision and ownership, then supplies the exact content and applicable schema and authority bindings to the connector. The connector maps the logical target to its private storage and mechanically checks supplied placement and preconditions without allocating identity or deciding lifecycle policy.
- reject destination collisions **and** reused assigned Atom IDs, including IDs retained **only** **in** historical authority. the legacy sealed route follows AN-S-1783@19; an unassigned Draft does **not** acquire an invented ID.
- create **`=1`** Atom per independently admitted Action. A several-Atom Workflow stops at the first failed Action, retains completed creations and leaves the remainder untouched. Retain each one-Atom Action's complete admission, preflight and storage-effect safeguards; do not promise a cross-Atom all-or-nothing effect.
- permit generic Carrier-construction mechanics while retaining responsibility for Atom admission, identity, Revision, one-Atom storage-effect safeguards, **and** effect semantics.
- Use the Doer authorization in AN-S-2481. Apply uses the sealed MCP envelope.
- admit any requested initial Status allowed by the Atom's applicable Role/Type Status model and transition conditions. Journal append is an independent observation attempt; its absence, incompleteness or failure neither blocks a created Atom nor authorizes replay.

## Details

CA-O-032 defines the operational Action; CA-E-303 supplies its automated conformance cases. exact Carrier syntax remains governed by Delivery authority rather than duplicated here.
