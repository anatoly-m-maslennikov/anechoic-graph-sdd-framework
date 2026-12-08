---
atom_family: SPEC
atom_id: AN-S-1142
concern:
  subject: "Artifact"
  path: "Model/Graph/Node"
  relation: "is_narrower_than"
container:
  component: C16
tier: 2
context:
  viewpoint: SWD
state:
  status: active
  version: 21
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Read generic Artifact metadata

# Read generic Artifact metadata

## Applicable when

use this Method **when** framework internals need selected frontmatter **and** derived identity for **=1** generic Artifact.

## Procedure

1. resolve **=1** generic Artifact carrier from the caller-supplied carrier identity **or** path, **without** applying ANECHOIC Atom selector semantics.
2. seal its path, filename, **and** source digest, **then** parse **only** its frontmatter **without** loading its body.
3. return the requested registered fields **and** carrier-derived identity; represent **every** absent field **and** **every** parse error explicitly.
4. mark the result as a form-agnostic helper result **and** retain the source identity **and** digest needed **to** attribute it.
5. return no mutation plan **and** do **not** expose this helper as a public substitute for `ATOM_READ`.

## Outcome

callers receive an attributable body-free metadata result for **=1** generic Artifact carrier.

## Failure or stop

return an explicit result for an absent carrier, ambiguous identity, unsupported field, **or** malformed frontmatter **without** mutation.
