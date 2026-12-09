## Summary

Graph/Node//Ephemeral//Session Context.Project Folder Manifest

## Meaning

Project Folder is the folder for the Project used by the session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def project_folder : PropertyManifest where
  property := ⟨"Project Folder"⟩
  subject := .owned (.node session_context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
