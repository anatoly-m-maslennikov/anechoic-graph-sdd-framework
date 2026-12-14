import BehaviorTraits.classify_invalid_input_and_internal_errors

namespace ModelCompiler

open FormalSpec

inductive Capability where
  | read_model_inputs
  | compile_model
  | publish_model
  | record_build_outcome
  deriving DecidableEq

def boundaries : DbBoundary Capability where
  allowed_calls := [.read_model_inputs, .compile_model, .publish_model, .record_build_outcome]
  caller := .any
  read_via_db_adapter_ro := ["atom_processor.mrt_atoms"]
  write_via_db_adapter_rw := ["canon.mrt_model", "canon.mrt_resolved_templates",
    "canon.ops_canon_applied", "canon.ops_canon_attempts", "canon.ops_canon_compile_issues"]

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

inductive SideEffect where
  | write_new_model_to_db
  | write_build_records
  deriving DecidableEq

def rebuild_model_contract : ApiContract SideEffect :=
  reporting_contract RebuildCommand BuildFailure ManifestWarning [.write_new_model_to_db, .write_build_records]

end ModelCompiler
