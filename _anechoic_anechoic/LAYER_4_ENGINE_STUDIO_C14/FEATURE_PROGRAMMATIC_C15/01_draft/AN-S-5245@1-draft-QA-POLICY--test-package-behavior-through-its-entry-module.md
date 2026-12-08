---
atom_family: SPEC
atom_id: AN-S-5245
container:
  component: C15
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: draft
  version: 1
  updated_at: "2026-11-30T11:38:16.674308+00:00"
---
## Summary

Test Package behavior through its entry Module

## Claim

### Prose Claim

For each `TESTS(T, P)` relation from the direct Test Package `P/P__tests`,
every resolved import from a Module in `T` into production code under
`P` must target the entry Module directly in `P`. Its suffix before the
file extension is `__shared` or `__public`. This applies to narrow
Module tests and to tests of behavior that spans several Modules.

Test helpers and `test_support` Packages follow the Test Package access
rules. Static reports violations with the importing file, line, and resolved
target. These findings do not affect the Static gate result.

## References

AN-S-3014, AN-S-4736, and AN-S-4740.
