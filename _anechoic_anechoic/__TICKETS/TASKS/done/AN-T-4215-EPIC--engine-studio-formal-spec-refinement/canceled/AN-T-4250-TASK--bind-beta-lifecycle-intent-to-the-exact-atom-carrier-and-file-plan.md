---
atom_family: TKT
atom_id: AN-T-4250
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-04T19:25:28.581824+00:00'
---
## Summary

Bind Beta lifecycle intent to the exact Atom carrier and file plan

## Work

Bind each admitted Atom lifecycle request to the verified source carrier for the selected Atom and Version. For Epic promotion, the caller names the exact Epic revision. The Tool reads the Project files to discover all affected predecessors and their companion trees. It derives the complete ordered file plan and checks every destination before the first write. If discovery is incomplete or any required destination fails validation, return one explicit error before writing. Bind verified receipts and any reported partial effect after dispatch to that plan.

## Done when

Lean accepts an exact Epic request that gives no file list when the Tool has complete discovery and all destinations pass. Lean refuses a substituted Atom or Version, an unrelated plan, incomplete discovery, an occupied destination, and any omitted, extra, or reordered mandatory effect. Keep the exact Draft no-op check. Adoption evidence verifies the same binding on the admitted native route. See the AN-T-4215 consolidated Programmatic Beta Draft review.