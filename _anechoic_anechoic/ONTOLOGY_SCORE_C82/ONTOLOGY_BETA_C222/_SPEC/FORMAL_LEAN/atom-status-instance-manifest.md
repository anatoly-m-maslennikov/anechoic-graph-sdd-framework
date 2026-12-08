## Summary

Atom Status Instance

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
