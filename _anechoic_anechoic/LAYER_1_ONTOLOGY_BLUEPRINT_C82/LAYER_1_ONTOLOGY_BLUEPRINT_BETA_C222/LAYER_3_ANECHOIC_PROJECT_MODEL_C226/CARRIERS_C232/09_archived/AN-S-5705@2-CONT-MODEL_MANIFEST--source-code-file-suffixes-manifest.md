---
Atom Family: SPEC
Atom ID: AN-S-5705
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5705@1
State:
  Status: archived
  Version: 2
---

## Summary

Source Code File Suffixes Manifest

## Meaning

These suffixes identify candidate source File types. The Project can admit source files with other names. [GitHub Linguist language catalog](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml)

## Formal Manifest

```lean
def source_code_file_suffixes : PatternManifest (String × NodeRef) where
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
```
