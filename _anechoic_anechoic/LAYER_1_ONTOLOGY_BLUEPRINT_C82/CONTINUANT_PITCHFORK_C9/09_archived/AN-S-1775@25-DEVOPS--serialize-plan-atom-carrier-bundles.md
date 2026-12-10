---
atom_family: SPEC
atom_id: AN-S-1775
container:
  component: C9
tier: 1
context:
  viewpoint: DevOps
state:
  status: "archived"
  version: 25
  updated_at: "2026-11-25T22:07:26.226011+00:00"
---
## Summary

Serialize Plan Atom Carrier Bundles

## Claim

### Prose Claim


Plan Atom Carrier Bundles.


a Plan Atom Carrier Bundle **must** consist of **`=1`** Markdown File Carrier **and** **`<=1`** optional matching Directory Carrier using the same canonical stem under CA-D-469-CORE_META_MODEL-DELIVERY--serialize-plan-carrier-stems.

- the Markdown file carries the Plan's own Properties **and** follows CA-D-470-CORE_META_MODEL-DELIVERY--serialize-plan-file-sections, including its mandatory Definition of Done.
- a matching directory organizes related Plan Carriers; it neither creates another Atom **nor** replaces the mandatory Markdown file.
- the file **and** optional directory represent the same identity, Summary, Label, **and** Status, checked under CA-D-480-CORE_META_MODEL-DELIVERY--keep-atom-addresses-consistent-with-carried-properties.
- related Plan files carry independent Atoms; they are **not** additional Carriers of the Hub's Claim.
