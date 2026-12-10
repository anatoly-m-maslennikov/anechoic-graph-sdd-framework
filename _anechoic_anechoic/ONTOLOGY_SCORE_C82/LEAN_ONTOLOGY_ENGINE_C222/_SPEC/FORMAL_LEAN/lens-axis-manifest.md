## Summary

Lens Axis Manifest

## Meaning

Lens classifies Spec Atoms by concern path.
Each Lens value is assigned independently of the other Axes.

## Formal Manifest

```lean
def lens_axis : AxisManifest where
  name := "Lens"
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list [
    "SPEC",
    "SPEC//DES",
    "SPEC//DES//DOM",
    "SPEC//DES//DOM//CONTINUANT",
    "SPEC//DES//DOM//OCCURRENT",
    "SPEC//DES//IO",
    "SPEC//DES//IO//INBOUND",
    "SPEC//DES//IO//INBOUND//Inbound DTA",
    "SPEC//DES//IO//INBOUND//Public API",
    "SPEC//DES//IO//INBOUND//UI",
    "SPEC//DES//IO//INBOUND//UI//UX",
    "SPEC//DES//IO//INBOUND//UI//VIZ",
    "SPEC//DES//IO//OUTBOUND",
    "SPEC//DES//IO//OUTBOUND//Consumed API",
    "SPEC//DES//IO//OUTBOUND//Outbound DTA",
    "SPEC//SWE",
    "SPEC//SWE//DevOps",
    "SPEC//SWE//QA",
    "SPEC//SWE//SWD",
    "SPEC//SWE//SWD//DBT",
    "SPEC//SWE//SWD//Internal API",
    "SPEC//SWE//SWD//Internal API//IPC",
    "SPEC//SWE//SWD//SWA",
    "SPEC//SWE//SWD//SWCS",
    "SPEC//SYS"
  ])
  applies_to := some [spec_atom_parent.source]

def lens_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ lens_axis.name, is_narrower_than, axis_parent.source⟩
```
