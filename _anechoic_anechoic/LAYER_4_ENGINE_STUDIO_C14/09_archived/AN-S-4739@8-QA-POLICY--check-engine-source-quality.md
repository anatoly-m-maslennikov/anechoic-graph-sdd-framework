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
  status: "archived"
  version: 8
  updated_at: "2026-11-30T15:25:16.613278+00:00"

---

## Summary

Check Engine source quality

## Claim

### Prose Claim

#### PROGRAMMATIC Standards

For PROGRAMMATIC source, check the C15 Standards for Module and function
size, line length, Python records, and authored web source. Apply the
Python record and web language checks to authored Project source.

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

#### Source size

Outside PROGRAMMATIC, when `enforce_source_size` is enabled, limit Python,
JavaScript, TypeScript, and Svelte modules to 6 KiB (6,144 source bytes).
Limit functions to 45 nonblank lines and four nested control-flow levels.
Use the locked frontend parser to measure web functions. Apply the 67 Rule
(AN-S-5197) to folders in the same scope.

Keep the line length gate disabled by default. When enabled, check source
covered by the root EditorConfig. Resolve EditorConfig Checker from the
locked Host Test environment before running Static. If it is unavailable,
stop and report how to prepare that environment.

#### Prose comments

Check source comments under AN-S-5183. Report prose comments by file and
line and fail without mutating source.

Apply AN-S-4740 and AN-S-1342 to Static cache placement.
