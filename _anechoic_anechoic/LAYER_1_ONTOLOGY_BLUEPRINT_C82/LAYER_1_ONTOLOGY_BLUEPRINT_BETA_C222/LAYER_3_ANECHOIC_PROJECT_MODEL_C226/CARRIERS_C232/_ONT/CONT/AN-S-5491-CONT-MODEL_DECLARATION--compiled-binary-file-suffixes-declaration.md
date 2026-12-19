---
Atom Family: SPEC
Atom ID: AN-S-5491
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5491@3
  - AN-S-5491@1
  - AN-S-5491@2
State:
  Status: active
  Version: 4
---

## Summary

Compiled Binary File Suffixes Declaration

## Meaning

These 20 suffixes nominate compiled code for execution, loading, or linking.
A Compiled Binary File can have any name. Binary Package status uses the admitted File type.
[C](https://github.com/github/gitignore/blob/main/C.gitignore) ·
[CPython](https://github.com/python/cpython/blob/main/.gitignore) ·
[Java](https://github.com/github/gitignore/blob/main/Java.gitignore) ·
[Erlang](https://github.com/github/gitignore/blob/main/Erlang.gitignore) ·
[Elisp](https://github.com/github/gitignore/blob/main/Elisp.gitignore) ·
[Android DEX](https://source.android.com/docs/core/runtime/dex-format) ·
[Node.js addons](https://nodejs.org/api/addons.html) ·
[Rust linkage](https://github.com/rust-lang/reference/blob/master/src/linkage.md)

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_pattern_declaration_template
namespace Anechoic.Model

def compiled_binary_file_suffixes : PatternDeclaration String where
  name := "Compiled Binary File suffix hints"
  rules := [
    ".a", ".beam", ".class", ".dex", ".dll", ".dylib", ".elc", ".elf", ".exe", ".ko",
    ".lib", ".node", ".o", ".obj", ".pyc", ".pyd", ".pyo", ".rlib", ".so", ".wasm"
  ]

def has_compiled_binary_file_suffix_hint (suffix : String) : Bool :=
  compiled_binary_file_suffixes.rules.contains suffix.toLower

end Anechoic.Model
```
