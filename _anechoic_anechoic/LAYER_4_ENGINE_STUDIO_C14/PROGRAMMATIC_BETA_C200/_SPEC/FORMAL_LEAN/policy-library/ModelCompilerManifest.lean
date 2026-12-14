import FormalSpecBackend

namespace ModelCompiler

open FormalSpec

inductive Capability where
  | read_staged
  | compile_model
  | publish_model
  deriving DecidableEq

structure Boundaries where
  allowed_calls : List Capability
  caller : String
  read_via_db_adapter_ro : List String
  write_via_db_adapter_rw : List String

def boundaries : Boundaries where
  allowed_calls := [.read_staged, .compile_model, .publish_model]
  caller := "Engine Runtime"
  read_via_db_adapter_ro := ["Staged Model Manifests", "Staged Templates"]
  write_via_db_adapter_rw := ["Compiled Model", "Resolved Templates", "Last applied formal hashes"]

inductive RebuildCommand where
  | rebuild_model

structure ManifestWarning where
  source : String
  diagnostic : String

inductive BuildError where
  | invalid_input (diagnostic : String)
  | read_failed (trace : String)
  | compile_failed (diagnostic : String)
  | publish_failed (trace : String)
  | outcome_unknown (trace : String)

inductive SideEffect where
  | write_new_model_to_db
  deriving DecidableEq

def rebuild_model_contract : ApiContract SideEffect where
  input := RebuildCommand
  output := Report BuildError ManifestWarning
  side_effects := [.write_new_model_to_db]

end ModelCompiler
