## Summary

Target Domain Axis Manifest

## Meaning

The target of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Manifest

```lean
def target_domain_axis : AxisManifest where
  name := "Target Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.target.axis_subject]

def target_domain_parent : ModelRelationFact :=
  axis_instance_parent target_domain_axis axis.parent_fact.source
```
