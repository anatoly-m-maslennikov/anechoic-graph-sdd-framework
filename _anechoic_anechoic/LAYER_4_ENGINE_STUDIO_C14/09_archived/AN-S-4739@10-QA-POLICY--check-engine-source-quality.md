---
atom_family: SPEC
atom_id: AN-S-4739
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: "2026-11-30T17:30:21.634278+00:00"

---

## Summary

Check Engine source quality

## Claim

### Prose Claim

#### Check settings

Read Static settings from the source checkout's Release `test_gates.toml`.
Each group sets `off`, `warning`, or `error`. Each check can inherit with
`default` or set its own status. Off skips the check. Warning allows
findings. Error makes findings fail Static. Import findings default to
warnings. State boundary analysis has its own setting.

Static verifies registered test coverage, suite settings, and the shared
launcher's test report location and format.

#### Analyzer profile

Check Python imports and mutable defaults with the required Static Ruff
selection F401 and B006. Use the committed Ruff formatter and
lint/complexity profile, including its configured C901 limits. This selection
does not make every Ruff rule required. Run the locked Mypy profile against
its declared targets.

#### Web analysis

Within the Static source roots, run each Package's declared `check:types`
script. Run `lint` when the Package declares it and configures typed ESLint.

#### Suppressions and evidence

Keep each local static-analysis suppression explicit, narrow, and justified
at its affected line or symbol. Record analyzer diagnostics, baseline, and
suppression evidence separately from runtime and behavioral checks. Apply
AN-S-3359 to floating promises and honor intentional shared-state exceptions
under AN-S-3355.

#### Size and complexity

Use AN-S-5050 and AN-S-5051 for Module and function limits. Report these
findings as warnings by default. Use the locked parser for authored web
source.

#### Prose comments

Check source comments under AN-S-5183. Report prose comments by file and line.

Apply AN-S-4740 and AN-S-1342 to Static cache placement.
