---
atom_family: TKT
atom_id: AN-T-4247
container:
  atom: AN-T-4215
priority: 2
context:
  template: question
state:
  status: draft
  version: 1
  updated_at: '2026-12-03T22:43:14.017611+00:00'
---
## Summary

Decide View Remove outcome after Result cleanup fails

## Context

On the C115 Draft review pin fed69214, workspace.rs:299–311 persists View removal and updates focus before releasing the Result pin. If unpin returns an error, the operation currently returns that error after the Workspace write. AN-S-2253 requires refusal of last-View removal and admitted Workspace routing.

## Decision

Keep the persisted View removal. If Result cleanup fails after that write, return the updated Workspace state and one explicit cleanup error in the same reply. Mark this outcome partial. Preserve the normal reply when cleanup completes. If removal fails before persistence, return the ordinary error.

## Acceptance

Bind the reply to the persisted Workspace and actual cleanup outcome. Retain last-View refusal and the existing caller and grant scopes. Prove that cleanup failure leaves the View removed and reports its error. Preserve the single invocation and do not retry cleanup automatically or infer the outcome from a transport loss.

The proposed Draft wire fields are `outcome: "partial"` and `cleanup_error: {code, message}` inside the returned Workspace result. The pinned Rust path still requires the corresponding implementation and proof.