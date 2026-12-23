import BootstrapCarrierValidation

open Lean Anechoic.C217.Bootstrap

/-- Batch driver for the packaged, trusted C217-to-C213 validation port. -/
def main (args : List String) : IO Unit := do
  let [request, reply, component] := args | throw (IO.userError "Expected request, reply and admitted Component")
  unless !component.trimAscii.isEmpty do throw (IO.userError "Missing pinned Component")
  let path := System.FilePath.mk request
  unless (← path.metadata).byteSize ≤ 16777216 do
    throw (IO.userError "Scoped validation input exceeds 16 MiB")
  let source ← IO.FS.readFile path
  unless source.utf8ByteSize ≤ 16777216 do throw (IO.userError "Scoped validation input exceeds 16 MiB")
  let carriers : List Carrier ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse source)))
  unless (carriers.map (·.path)).Nodup do throw (IO.userError "Repeated staged path")
  let results ← IO.ofExcept (carriers.mapM (validate component))
  IO.FS.writeFile reply (toJson results).compress
