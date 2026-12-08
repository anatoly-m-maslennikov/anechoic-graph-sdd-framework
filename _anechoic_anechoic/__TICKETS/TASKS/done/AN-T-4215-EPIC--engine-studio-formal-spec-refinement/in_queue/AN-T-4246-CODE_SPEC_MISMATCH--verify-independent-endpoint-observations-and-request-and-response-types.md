---
atom_family: TKT
atom_id: AN-T-4246
container:
  atom: AN-T-4215
priority: 2
context:
  template: code_spec_mismatch
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T21:45:57.133351+00:00'
---
## Summary

Verify independent Endpoint observations and request and response types

## Claim

The AN-T-4238 admission prototype checks that admitted, dispatched and returned records agree. It does not check their producer or stage provenance. Admission.lean lines 35–47 contain equality checks, and the positive control at 100–112 supplies the same object for all three slots. Binding at lines 12–22 and 67–77 compares required and optional names, not their types or the result and error contract. The current controls therefore establish neither independent runtime observations nor complete signature agreement.

## Work

Bind each observation to its authorized producer, stage, exact launch and invocation. Reject repeated evidence used for a different stage, and reject unknown provenance. Bind input types, required or optional semantics, defaults where declared, and result and error shapes to the exact Lean Endpoint contract. Preserve the existing missing-evidence failure and C115 grant scopes.

## References

AN-T-4238; AN-T-4239; AN-T-4215 worklog, AN-T-4238-lean-admission/Admission.lean.