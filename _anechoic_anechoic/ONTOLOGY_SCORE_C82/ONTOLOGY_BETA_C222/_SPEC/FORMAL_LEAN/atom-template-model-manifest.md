## Summary

Atom Template Model Manifest

## Meaning

An Atom Template names a concrete choice within an Atom family.
The family sets which Templates it accepts and whether it has a default.

## Formal Manifest

```lean
structure AtomTemplate where
  name : String
  scope : TemplateScope
  parent : NodeRef
  token : String
  aliases : List String := []
  default : Bool := false
  allows_omission : Bool := false

def AtomTemplate.ref (template : AtomTemplate) : NodeRef :=
  ⟨template.parent.name ++ "//" ++ template.name⟩

def AtomTemplate.accepts (template : AtomTemplate) (token : String) : Bool :=
  token == template.token || template.aliases.contains token

def template_in_branch (template : Option NodeRef) (ancestor : NodeRef) : Bool :=
  template.any fun ref => ref == ancestor || ref.name.startsWith (ancestor.name ++ "//")
```
