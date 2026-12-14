import ModelEngineContract

namespace ModelCompiler

open FormalSpec

inductive RebuildCommand where
  | rebuild_model

structure ManifestWarning where
  source : String
  diagnostic : String

inductive BuildFailure where
  | read_failed
  | compile_failed
  | publish_failed
  | outcome_unknown
  | record_outcome_failed
  | record_outcome_unknown

def rebuild_model : ExecutionContract Access where
  side_effects := (Api.SideEffects.from_access (access := Contract.access) (.db .rw)).database_writes
  caller := .any
  access := Contract.access.database_reads
  input := RebuildCommand
  output := CallReply (CallError BuildFailure) ManifestWarning Access
  traits := [classify_errors BuildFailure, derive_status_from_errors (CallError BuildFailure) ManifestWarning]

end ModelCompiler
