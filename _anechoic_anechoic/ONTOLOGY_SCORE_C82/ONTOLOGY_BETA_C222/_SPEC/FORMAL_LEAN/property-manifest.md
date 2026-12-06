# Property Manifest

## Meaning

Property belongs directly to the Graph and declares occurrence and value cardinalities.
An owned Property has one owner. A global Property has Model scope.
Use `after` to order a Property relative to a sibling.

## Formal Manifest

```lean
structure Property where
  name : String

def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩

def exactly (count : Nat) : Cardinality := ⟨count, some count⟩

inductive PropertyOwner where
  | node (ref : NodeRef)
  | property (ref : PropertyRef)

inductive PropertySubject where
  | owned (owner : PropertyOwner)
  | global

structure PropertyValue where
  cardinality : Cardinality
  value_type : Type := Empty
  allowed_values : Option (List value_type) := none
  authority : Option Authority := none
  accepts : value_type → Prop := fun _ => True

structure PropertyManifest where
  property : Property
  subject : PropertySubject
  cardinality : Cardinality
  value : PropertyValue
  after : Option PropertyRef := none

def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => ⟨owner.node, owner.path ++ [manifest.property.name]⟩

def cardinality_allows (cardinality : Cardinality) (count : Nat) : Bool :=
  decide (cardinality.minimum ≤ count) &&
    cardinality.maximum.all (fun maximum => decide (count ≤ maximum))

def atom_header : PropertyManifest where
  property := ⟨"Header"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

def atom_content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  after := some atom_header.ref
  value := { cardinality := exactly 0 }

def atom_id : PropertyManifest where
  property := ⟨"Atom ID"⟩
  subject := .owned (.property atom_header.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "Atom Family"]⟩
  value := { value_type := String, authority := some .ssot, cardinality := exactly 1 }

def atom_state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.property atom_header.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "Relations"]⟩
  value := { cardinality := exactly 0 }

def atom_version : PropertyManifest where
  property := ⟨"Version"⟩
  subject := .owned (.property atom_state.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "State", "Status"]⟩
  value := {
    value_type := Nat
    authority := some .ssot
    cardinality := exactly 1
    accepts := fun version => 1 ≤ version
  }
```

## Model Constraints

```lean
theorem PropertyManifest.owner_is_not_self (manifest : PropertyManifest) (owner : PropertyRef)
    (bound : manifest.subject = .owned (.property owner)) : manifest.ref ≠ owner := by
  intro same
  have lengths := congrArg (fun ref : PropertyRef => ref.path.length) same
  simp [PropertyManifest.ref, bound] at lengths
```
