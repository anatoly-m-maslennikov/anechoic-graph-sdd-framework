---
Atom Family: SPEC
Atom ID: AN-S-5705
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5705@4
  - AN-S-5705@1
  - AN-S-5705@2
  - AN-S-5705@3
State:
  Status: active
  Version: 5
---

## Summary

Source Code File Suffixes Declaration

## Meaning

These suffixes identify candidate source File types. The Project can admit source files with other names. [GitHub Linguist language catalog](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml)

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_javascript_source_file_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_pattern_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_python_source_file_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_rust_source_file_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_source_code_file_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_typescript_source_file_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def source_code_file_suffixes : PatternDeclaration (String × NodeRef) where
  name := "Source Code File suffix hints"
  rules := [
    (".py", python_source_file.ref),
    (".ts", typescript_source_file.ref),
    (".js", javascript_source_file.ref),
    (".rs", rust_source_file.ref)
  ]

def source_code_file_type_hint (suffix : String) : Option NodeRef :=
  (source_code_file_suffixes.rules.find? (fun entry => entry.1 == suffix.toLower)).map Prod.snd

def is_source_code_file_type (file_type : NodeRef) : Bool :=
  file_type == source_code_file.ref || source_code_file_suffixes.rules.any (fun entry => entry.2 == file_type)

end Anechoic.Model
```
