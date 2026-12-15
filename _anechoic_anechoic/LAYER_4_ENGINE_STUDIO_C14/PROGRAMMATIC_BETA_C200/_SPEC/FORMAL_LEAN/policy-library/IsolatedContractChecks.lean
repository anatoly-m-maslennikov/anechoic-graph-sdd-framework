import ModelCompilerManifest

open FormalSpec FormalSpec.Api

private def test_binding : IpcBinding :=
  ⟨.unix_domain_socket, "test_socket", "json_lines"⟩

private def status_contract : ImportContract ModelCompiler.Contract.access where
  module_name := "test"
  public_symbol := "read_status"
  input := .call "read_status"
  output := Api.Reply (CallError Unit) Bool
  typed_errors := Api.Reply.typed_errors (CallError.invalid_input (Cause := Unit) "Invalid request")
  side_effects := .none

#guard (ModelCompiler.Contract.rebuild_model test_binding).valid
#guard !(ModelCompiler.Contract.rebuild_model { test_binding with address_setting := "" }).valid
#guard !(ModelCompiler.Contract.rebuild_model { test_binding with message_protocol := "" }).valid
#guard (ModelCompiler.Contract.rebuild_model test_binding).input.endpoint == "rebuild_model"
example (binding : IpcBinding) :
    (ModelCompiler.Contract.rebuild_model binding).input.parameters = Unit := rfl
example :
    (ModelCompiler.Contract.rebuild_model test_binding).output =
      Api.Reply (CallError ModelCompiler.BuildFailure) Warning := rfl
theorem public_traits_use_expected_evidence :
    (ModelCompiler.Contract.rebuild_model test_binding).traits =
    [Trait.classify_errors, Trait.derive_status_from_errors, Trait.reply_correlation,
      Trait.preserve_settlement ModelCompiler.Contract.is_unknown_commit] := rfl
#guard (ModelCompiler.Contract.rebuild_model test_binding).call_scope == .project_runtime_instance
theorem public_caller_scope :
    (ModelCompiler.Contract.rebuild_model test_binding).caller = .any_component := rfl
#guard (ModelCompiler.Contract.rebuild_model test_binding).caller.permits (.component "Engine Runtime") &&
  (ModelCompiler.Contract.rebuild_model test_binding).caller.permits (.component "API Backend") &&
  !(ModelCompiler.Contract.rebuild_model test_binding).caller.permits (.external "operator")

example : (ModelCompiler.Contract.rebuild_model test_binding).output :=
  { result := .success, warnings := [⟨"Manifest skipped", none⟩] }
example : (ModelCompiler.Contract.rebuild_model test_binding).output :=
  { result := .fail ⟨.internal_error (.database (.commit_outcome_unknown "tx")) "trace", []⟩
    warnings := [⟨"Manifest skipped", none⟩] }
#guard status_contract.toApcContract.valid
#guard status_contract.input.endpoint == "read_status"
#guard status_contract.side_effects.database_writes.isEmpty
#guard !(ModelCompiler.rebuild_model.side_effects.contains (.db "atom_processor.mrt_atoms" .rw))
#guard !(Api.Access.valid { db := { rw := ["canon.mrt_model"] } })

example : List (Trait (Api.Reply (CallError Nat) Bool)) :=
  [.classify_errors, .derive_status_from_errors]
