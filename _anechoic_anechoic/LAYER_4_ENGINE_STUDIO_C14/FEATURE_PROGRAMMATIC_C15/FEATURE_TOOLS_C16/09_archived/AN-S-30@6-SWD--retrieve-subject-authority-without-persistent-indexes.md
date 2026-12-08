---
atom_family: SPEC
atom_id: AN-S-30
container:
  component: C16
tier: 4
context:
  viewpoint: SWD
state:
  status: archived
  version: 6
  updated_at: 2026-10-24 00:28:02 +0400
---
## Summary

Retrieve Subject Authority Without Persistent Indexes

# Retrieve Subject Authority Without Persistent Indexes

**to** retrieve applicable authority, the Tool **must** perform **all** of the following:

1. resolve **every** projected Atom's authoritative source from the selected source frontier using its retained Atom ID **and** Revision; fail closed **if** that binding is missing **or** ambiguous, the source is no longer current, **or** the projected Carrier bytes differ from the source. do **not** require **or** insert embedded Projection metadata.
2. derive GOVERNS **and** DEPENDS_ON indexes **in** memory.
3. seed exact matching governed Subject Paths **and** close **every** prerequisite transitively; fail closed on an unresolved prerequisite.
4. emit ordered source-backed Carrier records with their resolved source bindings.
5. write no persistent Subject Index Carrier **or** cache.


## Sources

- [CA-R-1241 — Require Source-Backed Subject Retrieval](../04_requirement/CA-R-1241-RETRIEVE_APPLICABLE_METHODOLOGY-CORE-REQUIREMENT--require-source-backed-subject-retrieval.md)
