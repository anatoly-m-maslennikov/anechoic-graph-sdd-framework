# Atom.Header.State.Version Manifest

## Meaning

Version distinguishes revisions of the same Atom.
An exact revision reference pairs Version with Atom ID.

## Formal Manifest

```lean
namespace Atom.Header.State

def version : PropertyManifest where
  property := ⟨"Version"⟩
  subject := .owned (.property Atom.Header.state.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "State", "Status"]⟩
  value := {
    format := Nat
    authority := some "SSOT"
    cardinality := exactly 1
    rule := some (.predicate (fun version => 1 ≤ version) (fun _ => inferInstance) (some 1))
  }

end Atom.Header.State
```

## Formal Validation

```lean
theorem atom_header_state_version_shape :
    (Atom.Header.State.version.cardinality, Atom.Header.State.version.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.State.version.value.format = Nat := ⟨rfl, rfl⟩
```

```lean
theorem atom_version_admits_one : (property_values_validation Atom.Header.State.version).check [(1 : Nat)] := by
  constructor
  · rfl
  · intro value member
    have same : value = (1 : Nat) := List.mem_singleton.mp member
    subst value
    exact Nat.le_refl 1

theorem atom_version_refuses_zero :
    ¬ (property_values_validation Atom.Header.State.version).check [(0 : Nat)] := by
  intro accepted
  have zero := accepted.2 (0 : Nat) (by simp)
  change 1 ≤ (0 : Nat) at zero
  omega
```
