import BootstrapCarrierValidation

open Lean Anechoic.Model Anechoic.C217.Bootstrap

/-- Check a candidate under the owner that C218 resolved from committed Structure. -/
def runAuthoring (additions : List AtomTemplate) (args : List String) : IO Unit := do
  let [request, reply, owner] := args | throw (IO.userError "Expected candidate, response and admitted owner")
  let path := System.FilePath.mk request
  let carrier : Carrier ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile path))))
  let verdict := match validateOwnedCandidate carrier owner additions with
    | .ok result => Json.mkObj [("result", toJson result)]
    | .error reason => Json.mkObj [("refusal", toJson reason)]
  IO.FS.writeFile reply verdict.compress
