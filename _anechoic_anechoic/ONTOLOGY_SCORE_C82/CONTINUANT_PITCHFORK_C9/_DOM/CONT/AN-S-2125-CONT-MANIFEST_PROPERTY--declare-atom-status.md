---
atom_family: SPEC
atom_id: AN-S-2125
concern:
  subject: Status
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom.Header.State
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  lens: DOM/CONT
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-2125@13
state:
  status: active
  version: 14
  updated_at: '2026-12-01T13:15:41+00:00'
---
## Summary

Declare Atom.Status

## Semantics

Status records an Atom revision's lifecycle state. The base Property
defines Current, Complete, Draft, and Archived. Every family inherits `draft` in
Draft and `archived` in Archived. A family declares only its additional
Status memberships. The effective membership map supplies the allowed values.

A Project Config Custom Model Property can add Current Ticket statuses.
Use the same bearer, Concern, and Ticket scope as the base declaration.
List the new values in `property.value.allowed`. The Model retains the
base values and puts Project-added values in Current. It reserves
Draft, Ready, Active, Archived, and In Progress.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, Property

class Property2125(Property):
    name = 'Status'
    bearer = Atom.Header.State
    field_options = {'kw_only': True}
    property.cardinality = 1
    property.value.cardinality = 1
    property.value.format = str
    property.value.group_names = ('Current', 'Complete', 'Draft', 'Archived')
    property.value.groups = {'draft': 'Draft', 'archived': 'Archived'}
```
