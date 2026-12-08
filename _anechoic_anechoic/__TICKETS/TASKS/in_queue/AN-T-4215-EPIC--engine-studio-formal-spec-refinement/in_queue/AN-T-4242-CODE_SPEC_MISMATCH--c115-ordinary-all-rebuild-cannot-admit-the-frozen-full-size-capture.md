---
atom_family: TKT
atom_id: AN-T-4242
container:
  atom: AN-T-4215
priority: 2
context:
  template: code_spec_mismatch
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T21:04:50.421116+00:00'
---
## Summary

C115 ordinary All rebuild cannot admit the frozen full-size capture

## Claim

AN-T-4190 requires full-size parity for the existing Workbench rebuild on the same frozen Project. On fed69214, C115 typed_publication/storage.rs lines 10–12 caps ordinary staging at 512 MiB and 8,192 parts. main.rs lines 491–504 leaves expanded_all unset. The retained framed meter records 572,262,614 bytes and 8,733 parts. That meter did not execute a commit. The measured stream cannot fit the ordinary source limits.

## Work

Resolve the ordinary, server-owned input envelope under AN-T-4190. Preserve exact Graph-enabled All scope, Project/basis/operation binding, bounded accounting and explicit refusal. Bind the finite envelope to admitted qualification and independently measured staging and commit headroom. Keep the disposable allowance separate from ordinary acceptance. This issue records an existing AN-T-4190 gap and adds no release prerequisite.

## References

fed69214f582ea23e7a3142bdc30eca8c7d66bc6; AN-T-4190; thr_5c2ngegjef/c115-adapter/native-map-framed-meter/run-01/HANDOFF.md.