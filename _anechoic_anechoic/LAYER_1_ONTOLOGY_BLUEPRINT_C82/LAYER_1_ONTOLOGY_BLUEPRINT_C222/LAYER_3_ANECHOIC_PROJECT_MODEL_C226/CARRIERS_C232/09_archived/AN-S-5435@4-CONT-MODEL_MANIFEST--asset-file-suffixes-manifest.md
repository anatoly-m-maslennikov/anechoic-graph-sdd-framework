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
  - AN-S-5435@1
  - AN-S-5435@2
  - AN-S-5435@3
State:
  Status: archived
  Version: 4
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
import Anechoic.Atoms.AN_S_5513
import Anechoic.Atoms.AN_S_5531
import Anechoic.Atoms.AN_S_5651
import Anechoic.Atoms.AN_S_5652
import Anechoic.Atoms.AN_S_5655
import Anechoic.Atoms.AN_S_5663
import Anechoic.Atoms.AN_S_5668
import Anechoic.Atoms.AN_S_5669
import Anechoic.Atoms.AN_S_5672
import Anechoic.Atoms.AN_S_5673
import Anechoic.Atoms.AN_S_5722
import Anechoic.Atoms.AN_S_5746
import Anechoic.Atoms.AN_S_5748
import Anechoic.Atoms.AN_S_5754
import Anechoic.Atoms.AN_S_5755
import Anechoic.Atoms.AN_S_5756
import Anechoic.Atoms.AN_S_5822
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
```
