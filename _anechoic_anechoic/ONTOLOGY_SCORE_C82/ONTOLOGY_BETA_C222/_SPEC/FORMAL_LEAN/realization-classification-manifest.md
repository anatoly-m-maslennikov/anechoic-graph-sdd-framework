## Summary

Realization Classification Pattern Manifest

## Meaning

The classifier takes Project-relative folder names and the count of admitted executable files in the subtree.
A `__tests` suffix takes precedence over `__agentic` when both occur on one path.
Module classification uses the owning Package type and the admitted File type. Markdown alone carries no executable classification.

## Formal Manifest

```lean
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

def classify_module (package_type file_type : NodeRef) : NodeRef :=
  if decide (file_type ∈ [executable_file.ref, source_code_file.ref, compiled_binary_file.ref]) then
    match realization_classification.rules.find? (fun (_, marked_package, _) =>
      decide (package_type = marked_package)) with
    | some (_, _, module_type) => module_type
    | none => programmatic_module.ref
  else asset.ref
```
