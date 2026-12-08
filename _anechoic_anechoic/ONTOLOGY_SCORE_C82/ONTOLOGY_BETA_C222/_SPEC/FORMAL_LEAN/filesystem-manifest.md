## Summary

Filesystem Manifest

## Meaning

A Filesystem organizes Files and Folders at named paths.
It provides path-based storage for Carriers.

## Formal Manifest

```lean
def filesystem_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem", is_contained_by, "Carrier"⟩
```
