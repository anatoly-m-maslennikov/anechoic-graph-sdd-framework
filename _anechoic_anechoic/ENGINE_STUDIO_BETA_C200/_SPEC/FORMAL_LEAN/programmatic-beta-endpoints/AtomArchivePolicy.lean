import AtomRevisionPolicy

namespace Anechoic.Programmatic.Endpoint.AtomPolicy

structure ArchiveRef where
  original : AtomRef
  archived : AtomRef
  deriving DecidableEq, Repr

/-- Offset zero preserves the version. The remaining candidates are preflight, before any write. -/
def planArchiveRef (original : AtomRef) (exactRefFree destinationFree : AtomRef → Bool) :
    Option ArchiveRef := do
  if !validVersion original.version then none else
  let increase ← (List.range 101).find? fun amount =>
    let candidate := { original with version := original.version + amount }
    validVersion candidate.version && (amount == 0 || exactRefFree candidate) && destinationFree candidate
  return ⟨original, { original with version := original.version + increase }⟩

example : planArchiveRef ⟨"A", 3⟩ (fun _ => false) (fun _ => true) =
    some ⟨⟨"A", 3⟩, ⟨"A", 3⟩⟩ := by decide

example : planArchiveRef ⟨"A", 3⟩ (fun candidate => candidate.version != 4)
    (fun candidate => candidate.version > 3 && candidate.version != 5) =
    some ⟨⟨"A", 3⟩, ⟨"A", 6⟩⟩ := by decide

example : planArchiveRef ⟨"A", 3⟩ (fun _ => true) (fun candidate => candidate.version >= 103) =
    some ⟨⟨"A", 3⟩, ⟨"A", 103⟩⟩ := by decide

example : planArchiveRef ⟨"A", 3⟩ (fun _ => true) (fun candidate => candidate.version >= 104) =
    none := by decide

example : planArchiveRef ⟨"A", 18446744073709551615⟩ (fun _ => true)
    (fun candidate => candidate.version > 18446744073709551615) = none := by decide

example : planArchiveRef ⟨"A", 0⟩ (fun _ => true) (fun _ => true) = none := by decide

end Anechoic.Programmatic.Endpoint.AtomPolicy
