---
atom_family: SPEC
atom_id: AN-S-3159
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "active"
  version: 5
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Identify local Packages in the Realization Graph

## Claim

### Prose Claim

Give each admitted local folder one Package node across languages. Determine its kind from its name and contents using AN-S-2596, AN-S-5240, AN-S-4837, AN-S-4838, AN-S-4917, and AN-S-4916.

Use the Test Package rule when a folder in the Project-relative path ends
in `__tests`. Use the Implementation Package rule for other Executable
Packages. A Test Package can target a Package or a Component.

Use the Agentic Package rule when an Asset Package path contains a folder
whose name ends in `__agentic`. Otherwise apply the ordinary Asset Package
rule.
