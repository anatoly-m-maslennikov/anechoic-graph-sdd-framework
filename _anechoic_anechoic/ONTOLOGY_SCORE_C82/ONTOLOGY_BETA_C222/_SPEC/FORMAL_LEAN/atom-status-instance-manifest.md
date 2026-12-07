# Atom Status Instance

## Meaning

A Status instance holds a value in the declared Status format.
It uses the format from the Status Property.

## Formal Manifest

```lean
namespace Atom.Header.State

structure Status where
  value : status.value.format

end Atom.Header.State
```

## Formal Validation

```lean
theorem status_instance_keeps_value :
    ∀ value : String, ({ value := value } : Atom.Header.State.Status).value = value := fun _ => rfl
```
