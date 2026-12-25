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
  status: draft
  version: 3
  updated_at: '2026-12-24T14:09:10Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4736@1
---

## Summary

Verify Programmatic Beta at supported boundaries

## Claim

### Prose Claim

#### Required evidence

Prioritize functional tests, end-to-end tests, and canaries. Functional tests assert a supported Beta Package, CLI, API, or
process boundary and observe real results and state changes. Use isolated
real files and databases where behavior depends on them. End-to-end tests
join the actual owning processes and interfaces. Canaries exercise a small
operator-visible path through the delivered runtime, not a fixture-only proxy.

Classify tests by the observable boundary they exercise, not by filenames or
Python runners. Record each required check with its entrypoint, category,
observable requirement, inputs, command and evidence path. A partial run,
missing fixture, or unrelated green suite does not satisfy a required gate.
When retiring a test, map any requirement still applicable to Beta to a
supported boundary check or report the gap as unverified.
