---
atom_family: SPEC
atom_id: AN-S-189
concern:
  subject: "Projection"
  path: "Model/Graph/Node//Artifact//Derived"
  relation: "is_narrower_than"
container:
  component: C16
tier: 2
context:
  viewpoint: SWD
state:
  status: active
  version: 19
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Generate one generic Artifact catalog

# Generate one generic Artifact catalog

## Applicable when

use this Method **when** one registered Artifact catalog **must** be materialized from its declared authoritative source frontier.

## Procedure

1. resolve the registered catalog definition, declared authoritative source frontier, selected fields, ordering rule, **and** output carrier.
2. read **every** declared source contribution **and** materialize the catalog **in** the declared stable order **without** adding independently authored facts.
3. attach the exact source frontier **and** generator identity **to** the derived output.
4. repeat generation against an unchanged frontier **and** require identical derived output.
5. return the materialized catalog as a non-authoritative Projection; do **not** decide **or** repair catalog currentness here.

## Outcome

the catalog is a deterministic non-authoritative Projection of its declared source frontier with stable ordering **and** explicit provenance.

## Failure or stop

do **not** materialize a catalog with unresolved declared sources, missing definition fields, unstable ordering, **or** generator-added meaning.
