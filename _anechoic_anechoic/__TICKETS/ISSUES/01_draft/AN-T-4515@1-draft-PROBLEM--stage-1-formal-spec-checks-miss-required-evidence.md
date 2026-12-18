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

- **C215.** The local Solution graph check accepted success after a required call failed. It also accepted a declared DB write without an operation or a commit receipt. The authored Canon builder publication proofs are separate. [Local Solution checker](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/policy-library/LocalSolution.lean)
- **C216.** A fixture with three compiled Specs and no implementation bindings produced zero findings. The local CLI maps zero findings to exit 0. [Local verifier](../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/verify_local.py)
- **C218.** The create/update and change-status manifest checks passed with a correctly named `Nat` in each Solution slot. The verifier does not compare these two Solution types with their Contracts. [Endpoint verifier](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/verify.sh)
- **C201 happy path.** Separate checks retain newer staging and admit a follow-up, but no single check exercises the running chain followed by one queued build through the same Runtime queue. [Runtime dispatch checks](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/RuntimeFormalDispatchChecks.lean)
- **C201 failure follow-up.** A Lean control reproduced a committed Model followed by a Structure error. Architecture stayed queued after Runtime returned to idle, so it could not run. [Runtime dispatch](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/RuntimeFormalDispatch.lean)

## Resolution criteria

Keep Stage 1 acceptance on the happy path. Check that a successful write has its actual commit receipt, each required Endpoint in the local review has a binding, and both C218 Solutions match their Contracts and return the saved Ref ID on success. Exercise a Model change during a successful chain and show exactly one follow-up using the newer input.

Keep the C201 failure case and any extended failure-path proofs as follow-up evidence. They do not block Stage 1 MVP or add retries, fallback, or recovery requirements.
