---
atom_family: TKT
atom_id: AN-T-4100
container:
  component: C75
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T15:05:09.898489+00:00'
---
## Summary

Rust to Lean with Charon and Aeneas

## Objective

Verify selected Rust implementation behavior against existing Formal Spec
Engine Contracts. Start with Atom carrier framing from AN-T-4099.

## Work

- Pin compatible Charon, Aeneas, Rust, and Lean versions. Extract the Rust
  frontmatter splitter to Lean with a reproducible command.
- Use C74 Implementation Verification to check the extracted splitter
  against the carrier framing Contract compiled by C75. Cover LF and CRLF,
  missing or malformed delimiters, and the byte boundary of the body.
- Check the proof in Lean. Record the source revision, tool versions, and
  any assumptions about external calls.

## Acceptance

A repeatable check compiles the extracted Lean and verifies the stated
framing properties with no admitted proof holes. The check reports
unsupported extraction and unmet proof obligations explicitly.
