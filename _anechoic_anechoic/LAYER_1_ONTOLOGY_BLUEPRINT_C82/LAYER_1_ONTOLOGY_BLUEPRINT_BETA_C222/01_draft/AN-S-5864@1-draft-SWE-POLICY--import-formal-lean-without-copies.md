---
Atom Family: SPEC
Atom ID: AN-S-5864
Context:
  Template: policy
  Specification:
    Tier: 2
    Viewpoint: SWE
Relations:
  IS_CONTAINED_BY: C222
State:
  Status: draft
  Version: 1
---

## Summary

Import formal Lean without copies

## Policy

For each admitted Formal Manifest, deliver exactly one Lean source module
under its owning Component. Extract the authored block verbatim. A consumer
uses Lean `import` to load the owning module. The number of extra source
copies in the delivery and its consumers must be zero.

## Details

Bind each delivered module to its source Atom revision and expected path.
Check that the module has one delivered source and that each consumer's
import resolves to the owner. Reject second source files, shadow modules,
and copied declarations in consumer source. Compare parsed declarations
so changes to whitespace or comments cannot hide a copy.

Report the source Atom revision, expected module, and offending path.
Use these failure cases when verifying the check. A renamed copy of a
module fails. A declaration pasted into a consumer fails. Two consumers
that import the same owning module pass.

The check covers the delivered Lean sources and the packages that use
them. The authored Markdown block is the source record. Compiler staging
files and compiled objects are build artifacts. An import-only index can
point to the delivered modules.
