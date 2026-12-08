---
atom_family: SPEC
atom_id: AN-S-1163
concern:
  subject: "Event Record"
  path: "Model/Graph/Node//Artifact//SSOT//Recorded"
  relation: "is_narrower_than"
container:
  component: C16
tier: 1
context:
  viewpoint: DES
state:
  status: active
  version: 22
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Reconcile Git and Journal provenance in both directions

# Reconcile Git and Journal provenance in both directions

the Toolset **must** provide deterministic, idempotent reconciliation **in** both directions between real-change Git commits **and** canonical Journal events. it **must** identify a Git commit **without** its expected Journal event, a Journal event whose bound real-change commit is absent **or** unreachable, duplicate action **or** event bindings, mismatched subject revisions **or** digests, **and** Journal-only commit watermark lag.

reconciliation **may** append missing evidence **only** **when** it can derive that evidence from sealed durable action state **and** reachable repository history **without** invention. **otherwise** it **must** preserve the discrepancy as explicit blocked state for operator resolution. a reconciled action **must** expose its action identity, Initiative, real-change commit SHA, Journal event identity, affected subject identity **and** revision **or** digest, **and** Journal-batch commit SHA.
