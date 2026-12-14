import BehaviorTraits.classify_invalid_input_and_internal_errors
import BehaviorTraits.derive_status_from_errors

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

def rebuild_model : ApiContract Access where
  side_effects := [
    .db "canon.mrt_model" .rw,
    .db "canon.mrt_resolved_templates" .rw,
    .db "canon.ops_canon_applied" .rw,
    .db "canon.ops_canon_attempts" .rw,
    .db "canon.ops_canon_compile_issues" .rw]
  caller := .any
  access := [.db "atom_processor.mrt_atoms" .ro]
  input := RebuildCommand
  output := CallReply (CallError BuildFailure) ManifestWarning Access
  traits := [classify_errors BuildFailure, derive_status_from_errors (CallError BuildFailure) ManifestWarning]

end ModelCompiler
