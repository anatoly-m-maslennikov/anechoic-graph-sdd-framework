---
Atom Family: SPEC
Atom ID: AN-S-5690
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5690@1
  - AN-S-5690@2
  - AN-S-5690@3
State:
  Status: archived
  Version: 4
---

## Summary

Realization Classification Pattern Manifest

## Meaning

The Package and Module classifiers use Project-relative folder names and the executable file count in the subtree.
A `__tests` suffix takes precedence over `__agentic` when both occur on one path.
Files in a zero-executable Agentic Package are Agentic Modules.
In other Packages, non-executable files are Assets. The Module type leaves the File type intact.
A Package is binary if it directly owns at least one Compiled Binary File. This status is independent of its Package type.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5428
import Anechoic.Atoms.AN_S_5429
import Anechoic.Atoms.AN_S_5436
import Anechoic.Atoms.AN_S_5437
import Anechoic.Atoms.AN_S_5490
import Anechoic.Atoms.AN_S_5525
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5668
import Anechoic.Atoms.AN_S_5675
import Anechoic.Atoms.AN_S_5676
import Anechoic.Atoms.AN_S_5705
import Anechoic.Atoms.AN_S_5726
import Anechoic.Atoms.AN_S_5727
import Anechoic.Atoms.AN_S_5822
def realization_classification : PatternManifest (String × NodeRef × NodeRef) where
  name := "Realization Classification"
  rules := [
    ("__tests", tests_package.ref, tests_module.ref),
    ("__agentic", agentic_package.ref, agentic_module.ref)
  ]

def classify_package (folder_names : List String) (executable_file_count : Nat) : NodeRef :=
  match realization_classification.rules.find? (fun (suffix, _, _) =>
    folder_names.any (·.endsWith suffix)) with
  | some (_, package_type, _) => package_type
  | none => if executable_file_count > 0 then programmatic_package.ref else asset_package.ref

def is_binary_package (package_id : String) (file_owners_and_types : List (String × NodeRef)) : Bool :=
  file_owners_and_types.any fun (direct_owner_id, file_type) =>
    direct_owner_id == package_id && decide (file_type = compiled_binary_file.ref)

def classify_module (folder_names : List String) (executable_file_count : Nat) (file_type : NodeRef) : NodeRef :=
  let package_type := classify_package folder_names executable_file_count
  if executable_file_count = 0 ∧ package_type = agentic_package.ref then agentic_module.ref
  else if file_type == executable_file.ref || file_type == compiled_binary_file.ref || is_source_code_file_type file_type then
    match realization_classification.rules.find? (fun (_, marked_package, _) =>
      decide (package_type = marked_package)) with
    | some (_, _, module_type) => module_type
    | none => programmatic_module.ref
  else asset.ref
```
