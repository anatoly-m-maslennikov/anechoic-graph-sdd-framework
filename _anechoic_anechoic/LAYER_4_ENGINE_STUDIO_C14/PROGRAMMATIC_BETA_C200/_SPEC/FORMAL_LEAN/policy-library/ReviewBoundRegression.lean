import BoundRegressionEvidence

open Lean BoundRegressionEvidence

private structure ReviewInput where
  id : String
  expected : Binding
  receipt : Receipt
  deriving FromJson

def main (args : List String) : IO Unit := do
  let [input, output] := args | throw (IO.userError "Expected review request and output paths")
  let checks : List ReviewInput ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile input))))
  let verdicts := checks.map fun item => Json.mkObj [
    ("id", toJson item.id), ("verdict", toJson (review item.expected item.receipt))]
  IO.FS.writeFile output (toJson verdicts).pretty
