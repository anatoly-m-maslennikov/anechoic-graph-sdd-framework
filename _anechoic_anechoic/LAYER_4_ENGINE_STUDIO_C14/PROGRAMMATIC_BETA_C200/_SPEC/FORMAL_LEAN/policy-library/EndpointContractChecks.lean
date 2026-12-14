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

#guard (ModelCompiler.Contract.rebuild_model test_binding).valid
#guard !(ModelCompiler.Contract.rebuild_model { test_binding with address_setting := "" }).valid
#guard !(ModelCompiler.Contract.rebuild_model { test_binding with message_protocol := "" }).valid
#guard (ModelCompiler.Contract.rebuild_model test_binding).input.endpoint == "rebuild_model"
example (binding : IpcBinding) :
    (ModelCompiler.Contract.rebuild_model binding).input.parameters = Unit := rfl
example :
    (ModelCompiler.Contract.rebuild_model test_binding).output = Api.Reply (CallError Failure) Warning := rfl
theorem public_traits_use_expected_evidence :
    (ModelCompiler.Contract.rebuild_model test_binding).traits =
    [Trait.classify_errors, Trait.derive_status_from_errors] := rfl
#guard (ModelCompiler.Contract.rebuild_model test_binding).call_scope == .project_runtime_instance
theorem public_caller_scope :
    (ModelCompiler.Contract.rebuild_model test_binding).caller = .any_component := rfl
#guard (ModelCompiler.Contract.rebuild_model test_binding).caller.permits (.component "Engine Runtime") &&
  (ModelCompiler.Contract.rebuild_model test_binding).caller.permits (.component "API Backend") &&
  !(ModelCompiler.Contract.rebuild_model test_binding).caller.permits (.external "operator")

private def reply_check := (ModelCompiler.Contract.rebuild_model test_binding).accepts_reply
#guard !reply_check (.done [] [])
#guard !reply_check (.done [⟨"canon.ops_canon_attempts", ""⟩] [])
#guard !reply_check (.done [⟨"foreign.table", "commit"⟩, ⟨"canon.ops_canon_attempts", "record"⟩] [])
#guard reply_check (.done [⟨"canon.ops_canon_attempts", "record"⟩] [])
#guard sibling.toApcContract.valid
#guard sibling.input.endpoint == "read_status"
#guard sibling.side_effects.database_writes.isEmpty
#guard !(ModelCompiler.rebuild_model.side_effects.contains (.db "atom_processor.mrt_atoms" .rw))
#guard !(Api.Access.valid { db := { rw := ["canon.mrt_model"] } })

example : List (Trait (Api.Reply (CallError Nat) Bool)) :=
  [.classify_errors, .derive_status_from_errors]
