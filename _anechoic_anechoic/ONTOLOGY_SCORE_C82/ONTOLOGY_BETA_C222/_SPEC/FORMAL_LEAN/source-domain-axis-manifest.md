## Summary

Source Domain Axis Manifest

## Meaning

The source of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Manifest

```lean
def source_domain_axis : AxisManifest where
  name := "Source Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.source.axis_subject]

def source_domain_parent : ModelRelationFact :=
  axis_instance_parent source_domain_axis axis.parent_fact.source
```
