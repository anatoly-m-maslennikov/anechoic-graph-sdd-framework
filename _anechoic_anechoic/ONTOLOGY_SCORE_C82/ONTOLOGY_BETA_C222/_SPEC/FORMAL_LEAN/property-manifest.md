# Property Manifest

## Meaning

Graph contains Property.
An owned Property has one owner. A global Property has Model scope.
Use `after` to order a Property relative to a sibling.

## Formal Manifest

```lean
structure PropertyRef where
  node : Option NodeRef
  path : List String
  deriving DecidableEq

structure Property where
  name : String

def exactly (count : Nat) : Cardinality := ⟨count, some count⟩

inductive PropertyOwner where
  | node (ref : NodeRef)
  | property (ref : PropertyRef)
  deriving DecidableEq

inductive PropertySubject where
  | owned (owner : PropertyOwner)
  | global
  deriving DecidableEq

structure PropertyManifest where
  property : Property
  subject : PropertySubject
  cardinality : Cardinality
  value : ValueDeclaration
  after : Option PropertyRef := none

structure AllowedValue (property : PropertyManifest) where
  value : property.value.format
  open_list : property.value.rule = some .open_list
```

```lean
def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => ⟨owner.node, owner.path ++ [manifest.property.name]⟩
```

```lean
def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩
```

## Formal Validation

```lean
def cardinality_allows (cardinality : Cardinality) (count : Nat) : Bool :=
  decide (cardinality.minimum ≤ count) &&
    cardinality.maximum.all (fun maximum => decide (count ≤ maximum))

def cardinality_validation (bounds : Cardinality) : Validation .real Nat where
  check := fun count => cardinality_allows bounds count = true

def property_occurrence_validation (property : PropertyManifest) : Validation .real Nat :=
  cardinality_validation property.cardinality
```

```lean
def PropertyManifest.allows (property : PropertyManifest) (value : property.value.format)
    (extensions : List (AllowedValue property) := []) : Prop :=
  property.value.allows value (extensions.map (·.value))
```

```lean
theorem PropertyManifest.owner_is_not_self (manifest : PropertyManifest) (owner : PropertyRef)
    (bound : manifest.subject = .owned (.property owner)) : manifest.ref ≠ owner := by
  intro same
  have lengths := congrArg (fun ref : PropertyRef => ref.path.length) same
  simp [PropertyManifest.ref, bound] at lengths
```

```lean
def property_namespace (property : PropertyManifest) : Lean.Name :=
  match property.subject with
  | .global => `Anechoic.Model
  | .owned (.node node) => Lean.Name.str `Anechoic.Model node.name
  | .owned (.property owner) =>
    let root := owner.node.elim `Anechoic.Model (fun node => Lean.Name.str `Anechoic.Model node.name)
    owner.path.foldl Lean.Name.str root

def property_name_validation : Validation .model String where
  check := fun name =>
    Validation.require (!name.trimAscii.isEmpty) "Property name must not be empty or blank"

def property_cardinality_validation : Validation .model Cardinality where
  check := fun cardinality =>
    Validation.require (cardinality.maximum.all (fun maximum => decide (cardinality.minimum ≤ maximum)))
      "cardinality minimum exceeds maximum"

def property_values_validation (property : PropertyManifest)
    (extensions : List (AllowedValue property) := []) :
    Validation .real (List property.value.format) where
  check := fun values =>
    (cardinality_validation property.value.cardinality).check values.length ∧
      ∀ value ∈ values, property.allows value extensions
```

```lean
def property_manifest_validation : Validation .model (List Lean.Name × List Lean.Name) where
  check := fun (declarations, validations) =>
    if let some command := declarations.find? (fun kind => kind != `Lean.Parser.Command.definition) then
      some (s!"{command} is not permitted in a Property Manifest. Only declare the Property here.")
    else if declarations.length != 1 then
      some s!"expected exactly one Property definition, found {declarations.length}"
    else if let some command := validations.find? (fun kind => kind != `Lean.Parser.Command.theorem) then
      some (s!"{command} is not permitted in Formal Validation. Only declare local constraint proofs here.")
    else none

def property_theorem_validation : Validation .model (Lean.Name × Lean.Expr) where
  check := fun (property, claim) =>
    Validation.require (claim.find? (·.isConstOf property)).isSome
      s!"must constrain its Property {property}"
```

```lean
example : cardinality_allows Atom.header.cardinality 0 = false ∧
    cardinality_allows Atom.header.cardinality 1 = true ∧
    cardinality_allows Atom.header.cardinality 2 = false := by decide

example : cardinality_allows Atom.content.cardinality 0 = false ∧
    cardinality_allows Atom.content.cardinality 1 = true ∧
    cardinality_allows Atom.content.cardinality 2 = false := by decide

example : cardinality_allows Atom.header.value.cardinality 0 = true ∧
    cardinality_allows Atom.header.value.cardinality 1 = false := by decide

example : cardinality_allows Atom.content.value.cardinality 0 = true ∧
    cardinality_allows Atom.content.value.cardinality 1 = false := by decide
```

```lean
example : ¬ (property_values_validation Atom.Header.State.version).check [(0 : Nat)] := by
  intro accepted
  have zero := accepted.2 (0 : Nat) (by simp)
  change 1 ≤ (0 : Nat) at zero
  omega
```

```lean
private def check_property_catalog (nodes : Array Name) (properties : Array (BlockOrigin × Name)) :
    Elab.Command.CommandElabM Unit :=
  Elab.Command.liftTermElabM do
    let node_refs ← nodes.mapM fun name => do
      return (name, ← normalize_value (mkApp (mkConst ``Node.ref) (mkConst name)))
    let mut property_refs : Array (Name × Expr) := #[]
    for (origin, name) in properties do
      let property := mkConst name
      let path := origin.manifest
      let reference ← normalize_value (mkApp (mkConst ``PropertyManifest.ref) property)
      if let some previous ← resolve_reference property_refs reference then
        throwError "{path}: {name}: duplicate Property reference already declared by {previous}"
      property_refs := property_refs.push (name, reference)

    let mut order : Array (Name × Name) := #[]
    for (origin, name) in properties do
      let property := mkConst name
      let path := origin.manifest
      let subject := mkApp (mkConst ``PropertyManifest.subject) property
      let resolved_subject ← Meta.whnf subject
      if resolved_subject.isAppOfArity ``PropertySubject.owned 1 then
        let owner ← Meta.whnf resolved_subject.appArg!
        if owner.isAppOfArity ``PropertyOwner.property 1 then
          unless (← resolve_reference property_refs owner.appArg!).isSome do
            throwError "{path}: {name}: unknown Property owner"
        else if owner.isAppOfArity ``PropertyOwner.node 1 then
          check_root_property path name property node_refs owner.appArg!
        else
          throwError "{path}: {name}: could not resolve Property owner"
      else unless resolved_subject.isConstOf ``PropertySubject.global do
        throwError "{path}: {name}: could not resolve Property subject"

      let after ← Meta.whnf (mkApp (mkConst ``PropertyManifest.after) property)
      if after.isAppOfArity ``Option.some 2 then
        let some sibling ← resolve_reference property_refs after.appArg!
          | throwError "{path}: {name}: after points to an unknown Property"
        let sibling_subject := mkApp (mkConst ``PropertyManifest.subject) (mkConst sibling)
        unless ← Meta.isDefEq (← normalize_value subject) (← normalize_value sibling_subject) do
          throwError "{path}: {name}: after must point to a sibling Property"
        order := order.push (name, sibling)
      else unless after.isAppOfArity ``Option.none 1 do
        throwError "{path}: {name}: could not resolve after reference"

    for (name, _) in order do
      let mut visited : Array Name := #[]
      let mut next := some name
      for _ in [:order.size + 1] do
        let some current := next | break
        if visited.contains current then
          throwError "{name}: cycle in sibling Property order"
        visited := visited.push current
        next := (order.find? (·.1 == current)).map Prod.snd
```

```lean
example : Atom.Header.State.version.ref.path = ["Header", "State", "Version"] := by decide
```

```lean
example : Atom.Header.relations.after = some ⟨some atom.ref, ["Header", "Context"]⟩ := rfl

example : Atom.Header.state.after = some Atom.Header.relations.ref := rfl

example : Atom.Header.Relations.is_blocked_by.ref.path =
    ["Header", "Relations", is_blocked_by.name] := rfl

example : Atom.Header.Relations.blocks.ref.path = ["Header", "Relations", blocks.source.name] := rfl

example : Atom.Header.Relations.is_blocked_by.value.authority = some "SSOT" := rfl

example : Atom.Header.Relations.blocks.value.authority = some "Derived" := rfl
```

```lean
example : Atom.Header.State.status.value.format = String := rfl

example : Atom.Header.State.status.value.cardinality = exactly 1 := rfl

example : ({ value := "active" } : Atom.Header.State.Status).value = "active" := rfl
```

```lean
def property_declaration_validation : Validation .model PropertyManifest where
  check := fun property =>
    property_name_validation.check property.property.name <|>
    property_cardinality_validation.check property.cardinality <|>
    property_cardinality_validation.check property.value.cardinality <|>
    Validation.require (property.value.authority.all authority_values.contains)
      "Property value Authority must be SSOT or Derived"

def allowed_value_validation {property : PropertyManifest} :
    Validation .model (AllowedValue property) where
  check := fun _ => property_declaration_validation.check property
```
