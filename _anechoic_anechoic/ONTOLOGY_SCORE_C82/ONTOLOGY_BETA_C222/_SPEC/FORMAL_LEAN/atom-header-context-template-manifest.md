# Atom.Header.Context.Template Manifest

## Meaning

Template names the template applied to the Atom.
The template determines its sections.

## Formal Manifest

```lean
namespace Atom.Header.Context

def template : PropertyManifest where
  property := ⟨"Template"⟩
  subject := .owned (.property Atom.Header.context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context
```

## Formal Validation

```lean
theorem atom_header_context_template_shape :
    (Atom.Header.Context.template.cardinality, Atom.Header.Context.template.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Context.template.value.format = String := ⟨rfl, rfl⟩
```
