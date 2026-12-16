import ModelEngineContract

namespace ModelCompiler

open FormalSpec

inductive BuildModelCommand where
  | build_model

structure ManifestWarning where
  source : String
  diagnostic : String

def execution_contract : ExecutionContract Access where
  side_effects := (Api.SideEffects.from_access (access := Contract.access) (.db .rw)).database_writes
  caller := .any
  access := Contract.access.database_reads
  input := BuildModelCommand
  output := CallReply (CallError BuildFailure) ManifestWarning Access
  traits := [classify_errors BuildFailure, derive_status_from_errors (CallError BuildFailure) ManifestWarning,
    typed_errors (CallError.typed_errors (Cause := BuildFailure))]

end ModelCompiler
