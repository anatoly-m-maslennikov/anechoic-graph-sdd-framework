---
atom_family: SPEC
atom_id: AN-S-4736
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-30T11:29:01.640855+00:00"

---
## Summary

Test functional behavior at supported Package entrypoints

## Claim

### Prose Claim

#### Required registration and selection

Required Functional cases are explicit entries in
`functional_test_modules`.

Affected-test selection is designed against the last verified baseline. It
selects changed Packages and transitive consumers through imports and declared
CLI, API, and manifest dependencies. The full suite runs when the dependency
graph is unknown or inadequate, or when a shared input affects all Packages.
Selector reports are compared with full-suite runs before adoption. Until the
selection is verified and adopted, the configured required suite is the
release authority.

#### Behavioral requirements

Functional tests use a supported public Package entrypoint. A private Package
is tested through its owning Package. Cases assert actual results, refusals,
and state changes. An isolated real filesystem or database is used when
behavior depends on it. Fakes are used for repeatable external failures.

#### Package test imports

When the Realization Graph derives `TESTS(T, P)` for the direct child
`P/P__tests`, a resolved import from any Module in `T` into production
code under `P` must target the entry Module directly in `P`.
The permitted entry suffixes are `__shared` and `__public`.
Test helpers in `T` and `test_support` Packages follow the Test Package
access rules. Static denies resolved imports that violate this rule.

Before retiring a private-detail test, verify equivalent requirement
coverage at a supported entrypoint.

#### Runtime

Functional tests run with the locked development runtime and test
dependencies. Profiling is off by default.
