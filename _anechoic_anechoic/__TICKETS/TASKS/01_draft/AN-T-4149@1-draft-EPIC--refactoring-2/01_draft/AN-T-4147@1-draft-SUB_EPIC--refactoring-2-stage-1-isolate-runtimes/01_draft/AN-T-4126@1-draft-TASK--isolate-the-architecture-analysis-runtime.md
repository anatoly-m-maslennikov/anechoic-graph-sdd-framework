---
atom_family: TKT
atom_id: AN-T-4126
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the Architecture Analysis Runtime

## Work

Isolate C73 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep code and Spec metrics and implementation verification available
through declared interfaces. Keep the Python analysis path.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Implementation

C73 is a peer-open Runtime at Layer 3. Its `architecture_analysis`
process accepts captured Python Code Unit and metrics inputs. C69 uses
one C73 process per Graph build for both operations. C73 owns the
analysis and keeps no persistent state.

C74 calls C75's `formal_verification` process for source pin checks,
HTTP Contract facts, and framing cases. C74 can write verification
evidence to a caller-selected path. C15 supplies the shared transport,
source input classification, and Lean string representation.

C69 at Layer 4 calls C73 at Layer 3. C73's peer-open policy allows it
to call C75 at Layer 3. C74 and C76 stay in C73.

## Verification

In the isolated rehearsal, 36 focused tests passed with Lean. These
cover Python Code Units, metrics, formal verification, shape
comparison, and warm Graph refresh. Both Import Ownership and
Manifest Code Access passed. The C88 source pins and Lean formal
comparison passed with AN-S-4935@3 and AN-S-5030@2. The Solution's
exact ANSWERS link was updated in source and its predecessor archived.

C63 Local Release remains pending on the sealed candidate.
