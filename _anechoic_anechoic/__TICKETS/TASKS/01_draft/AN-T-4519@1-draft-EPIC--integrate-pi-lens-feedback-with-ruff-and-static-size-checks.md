---
atom_family: TKT
atom_id: AN-T-4519
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-23T11:24:54Z'
---

## Summary

Integrate pi-lens feedback with Ruff and static size checks

## Objective

Give Pi agents fast, read-only source-quality feedback in Anechoic without changing which findings block the Static gate. Reuse the existing checks rather than porting their logic into pi-lens. This complements [AN-T-4506 · IDE for AI Agents](AN-T-4506@1-draft-EPIC--ide-for-ai-agents.md).

## Decomposition

1. Use the Engine's pinned Ruff and project configuration for file-level Python feedback. Preserve `C901` with a maximum cyclomatic complexity of 10 and match the existing lint and format-check options. Do not enable automatic formatting or fixes as part of this integration.
2. Evaluate Ruff `PLR0915` with a 25-statement limit as an advisory Python function-size hint in pi-lens. Compare boundary fixtures and cases where Ruff's count differs from Anechoic's. Do not add the hint to the blocking Ruff gate; omit it if it cannot be kept advisory or is too noisy.
3. Keep [`source_sizes.py`](../../../../LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/source_inventory/source_sizes.py) authoritative for statement counts: 25 per function and 150 per module, including its Python and web source coverage. Keep its nesting and parameter checks and the existing warning severity from [`test_gates.toml`](../../../../LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/test_gates.toml).
4. Run the existing `test_suite__pub.py --phase static` entry point through the locked Engine environment before Pi hands back code changes, not after every edit. Report warnings and errors separately. Leave unit, functional, and Docker suites on demand or in their existing CI lanes.

## Definition of Done

- A Pi session in Anechoic reports an over-complex Python function on edit, using the same Ruff rule and threshold as Static, without modifying the file.
- Fixtures at and above the 25- and 150-statement boundaries demonstrate that the canonical size check retains its existing counts and warning severity. If the Ruff hint is enabled, fixtures document any differences and show that it remains advisory.
- A deliberate repository-wide static violation is surfaced before task handoff through the existing Static suite. The same result is reproducible from the documented local command without Pi or pi-lens.
- A clean edit demonstrates that the full Static suite is not run on each file write, and that unrelated suites and global Pi settings remain unchanged.
