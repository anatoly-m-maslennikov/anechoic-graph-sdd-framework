## Summary

Spec Proposal Template Manifest

## Meaning

A Spec Proposal records the scope, proposal, and details of a proposed change.
It belongs to the Ticket Asset group.

## Formal Manifest

```lean
def spec_proposal_template : AtomTemplate where
  name := "Spec Proposal"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "spec_proposal"

def spec_proposal_template_parent : ModelRelationFact :=
  ⟨spec_proposal_template.ref.name, is_narrower_than, spec_proposal_template.parent.name⟩
```
