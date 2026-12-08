---
atom_family: SPEC
atom_id: AN-S-1160
container:
  component: C16
tier: 4
context:
  viewpoint: DES
state:
  status: archived
  version: 16
  updated_at: 2026-08-30 16:44:07 +0400
---
## Summary

Register extensible Tool capability classes

# Register extensible Tool capability classes

**every** Tool **must** register **=1** primary Tool kind: `finder` for strictly read-only retrieval **or** evaluation, **or** `doer` for governed mutation **or** materialization. `checker` is a registered Finder specialization that applies explicit Evaluation criteria **and** returns issues, evidence, **or** a verdict; additional specializations **may** extend a primary kind **only** through explicit registration of their semantics **and** interface obligations.

capability class is **not** an operation-semantics owner. the registered canonical Tool owns the behavior of its public operation; generic Artifact Tools own **only** form-agnostic mechanics, while ANECHOIC Markdown Atom Tools own Atom-specific identity, admission, lifecycle, **and** mutation behavior. a Doer **must** default **to** dry run **and** require explicit `--apply`; a Finder **must** never mutate.
