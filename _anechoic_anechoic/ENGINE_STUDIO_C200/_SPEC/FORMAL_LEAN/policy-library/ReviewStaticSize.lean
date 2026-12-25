import StaticSizeEvidence

open Lean StaticSizeEvidence

private structure ReviewInput where
  id : String
  expected : Binding
  observed : Binding
  measurement : Option Measurement
  deriving FromJson

def main (args : List String) : IO Unit := do
  let [input, output] := args | throw (IO.userError "Expected static size request and output paths")
  let checks : List ReviewInput ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile input))))
  let verdicts := checks.map fun check => Json.mkObj [
    ("id", toJson check.id), ("verdict", toJson (review check.expected check.observed check.measurement))]
  IO.FS.writeFile output (toJson verdicts).pretty
