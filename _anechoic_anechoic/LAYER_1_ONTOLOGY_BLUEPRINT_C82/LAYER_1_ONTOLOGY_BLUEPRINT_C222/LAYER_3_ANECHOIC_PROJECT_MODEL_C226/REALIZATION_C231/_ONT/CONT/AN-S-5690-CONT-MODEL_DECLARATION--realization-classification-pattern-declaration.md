---
Atom Family: SPEC
Atom ID: AN-S-5690
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5690@4
  - AN-S-5690@1
  - AN-S-5690@2
  - AN-S-5690@3
State:
  Status: active
  Version: 5
---

## Summary

Realization Classification Pattern Declaration

## Meaning

The Package and Module classifiers use Project-relative folder names and the executable file count in the subtree.
A `__tests` suffix takes precedence over `__agentic` when both occur on one path.
Files in a zero-executable Agentic Package are Agentic Modules.
In other Packages, non-executable files are Assets. The Module type leaves the File type intact.
A Package is binary if it directly owns at least one Compiled Binary File. This status is independent of its Package type.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_agentic_module_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_agentic_package_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_asset_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_asset_package_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_compiled_binary_file_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_executable_file_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_pattern_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_programmatic_module_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_programmatic_package_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_source_code_file_suffixes_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_tests_module_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_tests_package_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def realization_classification : PatternDeclaration (String × NodeRef × NodeRef) where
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

end Anechoic.Model
```
