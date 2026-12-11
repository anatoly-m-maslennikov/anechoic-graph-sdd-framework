---
Atom Family: SPEC
Atom ID: AN-S-5435
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5435@4
  - AN-S-5435@1
  - AN-S-5435@2
  - AN-S-5435@3
State:
  Status: active
  Version: 5
---

## Summary

Asset File Suffixes Manifest

## Meaning

These suffixes nominate common repository Asset File types.
A Markdown suffix selects the Markdown family. Its content distinguishes the two narrower types.
[GitHub non-code File types](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files) ·
[GitHub Linguist language catalog](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml) ·
[NDJSON](https://github.com/ndjson/ndjson-spec)

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_csv_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_gif_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_jpeg_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_json_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_markdown_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_ndjson_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_pattern_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_pdf_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_plain_text_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_png_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_svg_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_toml_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_tsv_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_xml_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_yaml_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_zip_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def asset_file_suffixes : PatternManifest (String × NodeRef) where
  name := "Asset File suffix hints"
  rules := [
    (".csv", csv_file.ref),
    (".gif", gif_file.ref),
    (".jpeg", jpeg_file.ref),
    (".jpg", jpeg_file.ref),
    (".json", json_file.ref),
    (".jsonl", ndjson_file.ref),
    (".markdown", markdown.ref),
    (".md", markdown.ref),
    (".ndjson", ndjson_file.ref),
    (".pdf", pdf_file.ref),
    (".png", png_file.ref),
    (".svg", svg_file.ref),
    (".toml", toml_file.ref),
    (".tsv", tsv_file.ref),
    (".txt", plain_text_file.ref),
    (".xml", xml_file.ref),
    (".yaml", yaml_file.ref),
    (".yml", yaml_file.ref),
    (".zip", zip_file.ref)
  ]

def asset_file_type_hint (suffix : String) : Option NodeRef :=
  (asset_file_suffixes.rules.find? (fun entry => entry.1 == suffix.toLower)).map Prod.snd

end Anechoic.Model
```
