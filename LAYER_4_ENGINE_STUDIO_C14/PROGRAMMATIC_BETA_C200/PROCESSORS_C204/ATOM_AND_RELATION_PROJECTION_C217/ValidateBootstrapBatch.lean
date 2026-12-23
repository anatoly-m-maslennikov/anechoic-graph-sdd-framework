import BootstrapCarrierValidation

open Lean Anechoic.C217.Bootstrap

/-- Batch driver for the packaged, trusted C217-to-C213 validation port. -/
def main (args : List String) : IO Unit := do
  let (request, reply, component, projectPath) ← match args with
    | [request, reply, component] => pure (request, reply, component, none)
    | [request, reply, component, projectPath] => pure (request, reply, component, some projectPath)
    | _ => throw (IO.userError "Expected request, reply, admitted Component and optional exact Project path")
  unless !component.trimAscii.isEmpty do throw (IO.userError "Missing pinned Component")
  let path := System.FilePath.mk request
  unless (← path.metadata).byteSize ≤ 16777216 do
    throw (IO.userError "Scoped validation input exceeds 16 MiB")
  let source ← IO.FS.readFile path
  unless source.utf8ByteSize ≤ 16777216 do throw (IO.userError "Scoped validation input exceeds 16 MiB")
  let carriers : List Carrier ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse source)))
  unless (carriers.map (·.path)).Nodup do throw (IO.userError "Repeated staged path")
  let results ← IO.ofExcept (validateBatch component projectPath carriers)
  IO.FS.writeFile reply (toJson results).compress
