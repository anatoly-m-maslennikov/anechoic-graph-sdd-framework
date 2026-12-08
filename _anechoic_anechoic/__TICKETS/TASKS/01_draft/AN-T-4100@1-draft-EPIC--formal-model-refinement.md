---
atom_family: TKT
atom_id: AN-T-4100
container:
  component: C9
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T08:31:48.375245+00:00'
---

## Summary

Formal Model Refinement

## Objective

Make Model declarations, classification, and instances clear in the Python eDSL. Keep Model Manifests as the source of Model rules and use the existing Formal Model Engine to compile and validate them.

## Scope

Use Node Manifest and Relation Manifest for Model declarations. Keep each property and Axis atomic. Use eDSL Manifests to expose every supported base class and function of the Model eDSL.

Name the declaration functions `primary_entity`, `property`, `relation`, `axis`, and `set_axis_branch`. These functions take keyword arguments only.

The Formal Claim on the `primary_entity` eDSL class defines the allowed contents of a Primary Entity Manifest. Declare the type and its optional parent. Reference the stable ID and the property path needed to reach it. For Atom those references are `header` and `header.atom_id`. Define properties, including Atom Content, in their own Manifests.

Separate type inheritance from inherited Axis assignments. Declare Components as Model types and use Component Manifests to declare their instances. Put an optional Formal Claim Explanation after the formal block to explain its meaning. Node Manifests have no Prose Claim section.

## Acceptance

The compiler admits the refined syntax, the Active sources migrate with traceable revisions, and the Model projections keep type inheritance distinct from Axis grouping. Verify the generated Model, runtime admission, and existing Lean checks against the same candidate.

## Scoped Model Invariants

Declare project revision uniqueness, Current Atom ID uniqueness, and Component
Manifest Viewpoint whitelist rules in the Model eDSL. Use the same admitted Model and
candidate Project inventory to evaluate them. Report the conflicting carriers or
Viewpoint selections with the rule that failed.

Prepare the Spec Proposal and Draft Manifests for review. After approval, compile
the declarations and verify the three rules through the existing validation path.

Drafts for review are AN-S-5209@1-draft, AN-S-3147@10-draft, and AN-S-3008@1-draft. The Spec Proposal is AN-T-4110.

## Implementation

The compiler accepts the five keyword-only Model declaration forms. The
Primary Entity declaration accepts the type name, optional parent, and a
stable ID path. Model assembly resolves the path against Property Manifests.

The pilot revised AN-S-3119, AN-S-3322, AN-S-4824, and AN-S-5013. AN-S-5207
carries the separate Prescribed branch assignment. AN-S-2607 declares the
Atom identity as `header.atom_id`. AN-S-3147 carries the existing Markdown
with YAML Front Matter rule. The generated classes and effective bindings
matched the baseline, and Lean accepted the candidate.

An isolated Project loaded the bundled Model, admitted a keyword-authored
Custom Model, and rebuilt the Model projections.

AN-S-5208 is the Draft eDSL Manifest for the Primary Entity declaration.
The full eDSL catalog, Component instance pilot, and remaining source
migration are open.
