---
atom_family: TKT
atom_id: AN-T-4498
container:
  atom: AN-T-4321
priority: 2
context:
  template: spec_proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T18:53:02.883262+00:00'
---

## Summary

Place Quality Assurance between Engine Studio and Release

## Proposed Spec

Engine Studio is layer 4, Quality Assurance is layer 5, and Release is
layer 6. Quality Assurance and Release are siblings of Engine Studio.
Keep Component IDs C27 for Release and C96 for Test Gates. Add C223 for
Quality Assurance under AN-S-5423.

Move Test Gates, the suite registry and settings, test environment
preparation, and test evidence ownership into Quality Assurance.
Tests remain with the Components whose behavior they verify. Keep the
false-positive register as reviewed QA evidence.

Move Release from DevOps to its new layer. Release builds and publishes
candidates, invokes the declared QA interfaces, and records the release
decision. Reuse the Studio configuration binding for both callers.

## Acceptance

Compile the new Project Structure. Check Release-to-QA dependency
direction and verify the Static, Functional, and packaged test entry
points. Verify candidate identity and gate evidence through the existing
Release flow before adoption.
