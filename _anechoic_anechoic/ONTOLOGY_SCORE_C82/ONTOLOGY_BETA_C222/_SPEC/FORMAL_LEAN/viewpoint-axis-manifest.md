## Summary

Viewpoint Axis Manifest

## Meaning

Viewpoint classifies Specs independently of the other Axes.
Ontology/Continuant uses `ONT/CONT`. Ontology/Occurrent uses `ONT/OCCU`.

## Formal Manifest

```lean
def ontology_viewpoints : List String := ["ONT/CONT", "ONT/OCCU"]

def viewpoint_axis : AxisManifest where
  name := "Viewpoint"
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ([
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
  ] ++ ontology_viewpoints))
  applies_to := some [spec_atom_parent.source]

def viewpoint_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ viewpoint_axis.name, is_narrower_than, axis_parent.source⟩
```
