---
atom_family: SPEC
atom_id: AN-S-1346
container:
  component: C20
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 11
  updated_at: 2026-10-24 02:14:24 +0400
---
## Summary

Reject interface bypass of governed Doers

# Reject interface bypass of governed Doers

## Claim checked

An App interface cannot bypass its declared backend-service contract **or** become
a second project-authority mutation path.

## Test case

Submit one Operator-interface request that would change project authority
through the frontend, service API, direct derived-database access, **and** the
declared governed Doer path.

## Acceptance criteria

**only** the governed Doer path can apply the request. Every bypass is rejected
**without** changing governed source, derived state, **or** Runtime evidence.

## Failure disposition

Reject the interface **when** a bypass succeeds, mutates **any** carrier, **or** obscures
which declared service **and** Doer owned the request.

## Sources

- [OWASP Secure Coding Practices](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/stable-en/02-checklist/05-checklist)
- [Python documentation: unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
