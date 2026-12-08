---
atom_family: TKT
atom_id: AN-T-4236
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T18:13:29.515182+00:00'
---
## Summary

Bind the C62 Model generation and Structure publication

## Finding

AN-S-3379@5 answers AN-S-3088@28. Accepted @29 adds compile_committed_generation and open_committed_model. The Solution still covers only a coarse cold-build sequence and can reach success without a matching Model and Structure receipt.

CS2 AN-S-3090@13 admits reviewed Model access from both C21 and C45. C21 also declares C53 project_admission, which returns a Project binding and Tool policy. The declarations alone do not establish whether both processes need to load the same reviewed Model.

## Done when

Embed the C62 Contract and bind its Solution to the exact accepted successor. Verify the compiler descriptor and module bytes, matching Project and Structure fingerprint, and the durable owner receipt for committed-generation adoption. Keep the previous Structure on a failed refresh and admit a changed Model only on restart.

Keep CS2 generation ownership and CS3 atomic replacement. Compare the admitted C21 startup consumers with the existing C53 receipt. Retire redundant Model loading only if the same admitted startup duties can use that receipt. Preserve actual bindings and existing Stage 2 order.