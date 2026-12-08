# Atom Manifest

## Meaning

Header and Content are the two root Properties of an Atom.
The Atom takes its identity from Header.Atom ID.

## Formal Manifest

```lean
def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content"]
  authority := "SSOT"

def atom_parent : ModelRelationFact :=
  ⟨atom.ref.name, is_narrower_than, node_parent.source⟩

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Atom ID"]⟩
```

## Formal Validation

```lean
structure AtomRootProperty where
  label : String
  occurrences : Cardinality
  values : Cardinality

def atom_root_property (property : PropertyManifest) : AtomRootProperty :=
  ⟨property.property.name, property.cardinality, property.value.cardinality⟩

def atom_validation : Validation .model (List String × List AtomRootProperty) where
  check := fun (labels, root_properties) =>
    let required := ["Header", "Content"]
    Validation.require
      (labels.isPerm required && (root_properties.map (·.label)).isPerm required)
      "Atom root Properties must be exactly Header and Content" <|>
    Validation.require
      (root_properties.all fun property => property.occurrences == exactly 1)
      "Atom root Properties must each occur exactly once" <|>
    Validation.require
      (root_properties.all fun property => property.values == exactly 0)
      "Atom root Properties must hold zero direct values"
```

```lean
#guard (atom_validation.check (atom.properties, [atom_root_property Atom.header, atom_root_property Atom.content])).isNone

#guard atom_validation.check
  (atom.properties ++ ["Extra Root"], [atom_root_property Atom.header, atom_root_property Atom.content]) ==
  some "Atom root Properties must be exactly Header and Content"

#guard atom_validation.check
  (atom.properties, [atom_root_property Atom.header, { atom_root_property Atom.content with occurrences := ⟨0, some 1⟩ }]) ==
  some "Atom root Properties must each occur exactly once"
```
