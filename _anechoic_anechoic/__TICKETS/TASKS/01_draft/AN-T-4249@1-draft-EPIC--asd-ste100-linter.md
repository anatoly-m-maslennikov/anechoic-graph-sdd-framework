---
atom_family: TKT
atom_id: AN-T-4249
container:
  component: C96
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-03T22:03:52+00:00'
---
## Summary

ASD-STE100 Linter

## Outcome

Check English prose across Anechoic with a pinned ASD-STE100 linter.
Report writing-style findings and terminology conflicts as separate
diagnostics. Preserve Spec meaning and established project terms.

## Work

1. Add the pinned upstream linter with its MIT notice. Extract English
   prose from Markdown, source docstrings and comments, and UI copy.
   Exclude code, link targets, YAML metadata, and quoted source text.
2. Report findings for changed first-party prose in the Static gate.
   Add a full audit with archived revisions and installed mirrors
   identified separately.
3. Add a terminology check. Use the terms admitted by Anechoic and
   explicit aliases supported by its Specs. Exempt quoted, historical,
   and external uses when their original terms matter.
4. Apply the checks to 50 Spec Atoms. Revise the flagged passages where
   the fix preserves the Claim and requirement strength. Record justified
   exceptions. Review the same Specs for missed prose and terminology
   problems. Update the rules where the evidence shows a defect.

## Definition of Done

- The exact upstream revision and MIT notice accompany the linter.
  Static reports findings as warnings. The full audit identifies the
  files, rules, and terminology findings.
- Tests cover Markdown extraction, including both fence styles and
  link destinations, plus the supported source and UI prose.
- The 50-Spec report records the exact revisions, before and after
  findings, preserved exceptions, and problems missed by automation.

## Pilot result

Revised 50 Spec Atoms. The adjusted linter reported 59 writing-style
findings and 4 terminology findings before the edits. The same checks
reported zero findings afterward.

A separate review found 14 legacy executable paths absent from the
checkout. Confirm which legacy bindings still apply before editing
those references.
