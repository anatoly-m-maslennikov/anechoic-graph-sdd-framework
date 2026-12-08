---
atom_family: TKT
atom_id: AN-T-4241
container:
  atom: AN-T-4215
priority: 2
context:
  template: question
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T21:04:19.821478+00:00'
---
## Summary

Decide whether C115 may restage a watcher publication before commit

## Concern

Does the Stage 2 no-automatic-retry rule permit C115 to restage once inside the same watcher Atom publication invocation when a concurrent unsaved Run adds a Result after the first writer snapshot?

## Details

On fed69214f582ea23e7a3142bdc30eca8c7d66bc6, C115 typed_publication.rs lines 636–667 open overlap only for the sealed native watcher scope. Lines 731–753 start work, close Run admission, compare Result membership, and, if it changed after successful staging, roll back the uncommitted attempt and restage the same sealed generation once. Lines 755–789 reconcile Results and return only the final invocation outcome. A staging error does not enter the restage branch.

The reviewed AN-T-4180 Draft, Failure handling for remaining Tasks, prohibits automatic retry or fallback of a failed invocation. The current C115 endpoint Draft does not classify a pre-commit restage. Decide whether the one same-invocation restage remains allowed or C115 must return one explicit error and await a separate caller invocation on membership change. Keep the existing failure fences and no fallback in both cases.

## Decision

Allow one pre-commit restage in the same native watcher Atom publication invocation. Require successful initial staging, a sealed watcher scope, and changed Result membership after the Result fence closes.

Complete the rollback before restaging the same sealed upload. Keep the fence, use a fresh transaction, and recheck the original scope and pins. A failed invocation ends with one error and no automatic retry or fallback.

The C115 Lean pilot binds this policy directly to `atom_publication_commit`. Its positive and refusal controls passed. Stage 2 acceptance remains governed by AN-T-4190.
