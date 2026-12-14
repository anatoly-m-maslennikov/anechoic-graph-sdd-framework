import ModelCompilerManifest

open FormalSpec FormalSpec.Api

private def test_binding : IpcBinding :=
  ⟨.unix_domain_socket, "test_socket", "json_lines"⟩

private def sibling : ImportContract ModelCompiler.Contract.access where
  module_name := "test"
  public_symbol := "read_status"
  input := .call "read_status"
  output := Bool
  side_effects := .none

theorem contract_effects_match_execution (binding : IpcBinding) :
    (ModelCompiler.Contract.rebuild_model binding).side_effects.database_writes =
      ModelCompiler.rebuild_model.side_effects := rfl

#guard (ModelCompiler.Contract.rebuild_model test_binding).toApcContract.valid
#guard (ModelCompiler.Contract.rebuild_model test_binding).input.endpoint == "rebuild_model"
example (binding : IpcBinding) :
    (ModelCompiler.Contract.rebuild_model binding).input.parameters = Unit := rfl
#guard (ModelCompiler.Contract.rebuild_model test_binding).traits.map (·.name) ==
  ["classify_errors", "derive_status_from_errors"]
#guard sibling.toApcContract.valid
#guard sibling.input.endpoint == "read_status"
#guard sibling.side_effects.database_writes.isEmpty
#guard !(ModelCompiler.rebuild_model.side_effects.contains (.db "atom_processor.mrt_atoms" .rw))
#guard !(Api.Access.valid { db := { rw := ["canon.mrt_model"] } })

example : List (Trait (Api.Reply (CallError Nat) Bool)) :=
  [.classify_errors, .derive_status_from_errors]
