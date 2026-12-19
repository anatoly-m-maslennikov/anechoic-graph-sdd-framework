---
atom_family: TKT
atom_id: AN-T-4515
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: draft
  version: 1
  updated_at: '2026-12-18T18:39:12Z'
---

## Summary

Stage 1 formal Spec checks miss required evidence

## Claim

### Prose Claim

The Stage 1 Lean suite passed at `ca9b165492d21db8f3824051f217832d841eebb4`. Targeted controls found four defects and one missing acceptance trace. This Problem tracks all five under [AN-T-4514](../../TASKS/01_draft/AN-T-4514@1-draft-EPIC--rebuild-engine-studio-for-v0-6.md).

## Evidence

- **C215.** The local Solution checker now rejects a success reply after a failed call and reports effectful graphs without receipt evidence as unverified. The Canon builders retain their typed publication proofs for the exact invocation and candidate. [Local Solution checker](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/policy-library/LocalSolution.lean)
- **C216.** A fixture with three compiled Specs and no implementation bindings previously produced zero findings. The local verifier now reports a missing binding for each required Endpoint and exits 2. The checked slice records the exact bound Code Units and source hashes. [Local verifier](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/verify_local.py)
- **C218.** The Endpoint verifier checks both authored Solutions against their own Contract request and reply types. Both previously passed with a correctly named `Nat` in the Solution slot. The verifier now rejects that control for each Endpoint. [Endpoint verifier](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/verify.sh)
- **C201 happy path.** Separate checks retain newer staging and admit a follow-up, but no single check exercises the running chain followed by one queued build through the same Runtime queue. [Runtime dispatch checks](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/RuntimeFormalDispatchChecks.lean)
- **C201 failure follow-up.** A Lean control reproduced a committed Model followed by a Structure error. Architecture stayed queued after Runtime returned to idle, so it could not run. [Runtime dispatch](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/RuntimeFormalDispatch.lean)

## Resolution criteria

Keep Stage 1 acceptance on the happy path. Check that a successful write
has the commit receipt for its invocation and candidate. Require a source
binding for every Endpoint in the named local slice. Check both C218
Solution signatures against their own Contracts.

Check the saved `{source}` reply for create or edit and the saved
`{ref_id}` reply for change status. Exercise a Model change during a
successful chain and show exactly one follow-up using the newer input.

## Follow-up evidence

Keep declared errors, native transaction settlement, owner receipts and
refusals in their Contracts and focused checks. Track these extended
failure scenarios here, outside the Stage 1 acceptance trace.

- C202 and C209. Loss after possible dispatch, foreign or malformed
  replies, and cleanup failure after confirmed creation. Retain the
  matching create receipt and correlate the database path and server
  instance. Check forged and prior-instance handles and reservation
  behavior when a transaction reply is missing or foreign.
- C201 and the builders. Uncertain dispatch until owner settlement,
  unresolved attempts at restart, and the recorded Structure error
  that leaves Architecture queued. Exercise the staging release
  reservation through exact removal settlement.
- C206 and C207. Loss after Tool dispatch and preservation of an unknown
  outcome across the forwarding boundary.
- C217. Keep the proposed missing-path-outcome safeguard deferred.

These proofs preserve the existing outcome rules. A later invocation
requires an independent trigger or request.
