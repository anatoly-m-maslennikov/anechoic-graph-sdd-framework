---
atom_family: SPEC
atom_id: AN-S-2340
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 14
  updated_at: 2026-10-27 19:59:59 +0400
---
## Summary

Register Realization Graph Projection Type

# Summary

Register Realization Graph Projection Type

## Scope

the anechoic Project Configuration registration of the `realization_graph` Projection Type.

## Claim

the anechoic Project Configuration **must** register `realization_graph` as a specialized non-authoritative Projection Type for understanding existing Implementation **and** supporting reverse engineering into proposed RMED.

## Details

- registration uses the accepted specialized graph specification **and** the general Projection guarantees of CORE_META_MODEL; it does **not** add this Type **to** the universal Core requirements of other Projects.
- registration **and** activation remain distinct. the configured activation follows CA-R-1631; accepting this registration does **not** activate the Projection.
- the output remains a Projection under CA-R-1746. its permitted Implementation contribution under CA-R-1568 is **not** an Atom Content Role assigned **to** the Projection.
