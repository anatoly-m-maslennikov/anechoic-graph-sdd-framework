---
atom_family: SPEC
atom_id: AN-S-1849
container:
  component: C21
tier: 3
context:
  viewpoint: QA
state:
  status: archived
  version: 15
  updated_at: 2026-10-27 06:04:45 +0400
---
## Summary

Reject an unsealed or unacknowledged Atom mutation

# Reject an unsealed or unacknowledged Atom mutation

## Claim checked

MCP delegates an Atom mutation **only** with one authorized Initiative **and** returns success **only** from the canonical Tool's acknowledged outcome.

## Test case

Submit one mutation request with a missing Initiative, **then** a request whose canonical Tool returns an unacknowledged result.

## Acceptance criteria

Both requests fail explicitly; MCP neither resolves a target nor reports success.

## Failure disposition

Reject the MCP mutation boundary **and** retain the canonical Tool as the operation owner.
