import C211DatabaseAlignmentFixtures

/- Spec-vs-spec fixture: C211's actual staged transaction is projected into the
   C209/C202 admission model, and its typed transaction is sent through C209's
   actual correlated write solution. No implementation or SQL execution is modeled. -/
namespace C211DatabaseAlignmentChecks

open Anechoic.AnechoicLoad Anechoic.Foreground Anechoic.LocalDatabase
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.DbAdapter.Solution
open FormalSpec FormalSpec.Api

open C211DatabaseAlignmentFixtures

-- C211 generates the finish, capture/create, expiry, insertion, drop, and
-- malformed-ingestion statement in one transaction, including the temp DDL.
#guard staged.transaction_id == "attempt-1/stage" &&
    staged.first.sql == (Anechoic.AnechoicLoad.StageSql.finish_attempt
      request.attempt_id batch.generation batch.previousGeneration true).sql &&
    staged.rest.length == 5 &&
    (staged.rest.map SqlStatement.sql) ==
      ((Anechoic.AnechoicLoad.StageSql.write_versions request.attempt_id true
        (Lean.Json.arr #[])).map SqlStatement.sql ++
       ["INSERT INTO anechoic_loader.stg_ops_ingestion_issues_atoms " ++
        "(attempt_id, filename, filepath, code, message) VALUES (?, ?, ?, ?, ?);"]) &&
    (match writeCall.operation with
     | .transaction handle tx statements =>
       handle == writer.connection_id && tx == staged.transaction_id &&
         statements.map SqlCommand.text == (staged.first :: staged.rest).map SqlStatement.sql
     | _ => false)

/-- A real C211 multi-statement transaction requires exactly the authenticated
    loader operation/capability and both Project/Runtime/instance/database grants. -/
example : admitsSqlInventory admission = true ∧
    admitsDbSql admission openingAdmission opening = true ∧
    admitsDbSql (admissionFor staged) openingAdmission opening = true ∧
    admitsSqlInventory { admission with internalBatch := none } = false ∧
    admitsDbSql { admission with internalBatch := none } openingAdmission opening = false ∧
    admitsDbSql wrongOperation openingAdmission opening = false ∧
    admitsDbSql { admission with adapterGrant := openingAdmission.adapterGrant }
      openingAdmission opening = false ∧
    admitsDbSql { admission with call := { writeCall with database :=
      ⟨"foreign-db", "storage-pin"⟩ } } openingAdmission opening = false ∧
    admitsDbSql { admission with observedScope :=
      ⟨"foreign-project", scope.runtime, scope.instanceId⟩ } openingAdmission opening = false ∧
    admitsDbSql { admission with observedScope :=
      ⟨scope.project, scope.runtime, "foreign-instance"⟩ }
      openingAdmission opening = false ∧
    admitsDbSql admission openingAdmission { opening with connection :=
      { opening.connection with database := ⟨"foreign-db", "storage-pin"⟩ } } = false := by decide +native

private def exchange : Exchange :=
  ⟨"server", "invoke-stage", "trace", by decide, by decide, by decide⟩
private def receipt : CommitReceipt := ⟨writer, staged.transaction_id, "commit-1"⟩
private def server (results : Option (List (Option QueryRows))) : ServerCalls where
  create_database := fun _ _ => .not_dispatched
  open_database := fun _ _ _ => .not_dispatched
  execute_query
    | .ro, _, _ => .not_dispatched
    | .rw, _, _ => match results with
      | none => .reply_unavailable
      | some slots => .reply_received exchange.server_instance
          ⟨exchange.invocation_id, { result := .ok ⟨receipt, slots⟩ }⟩
private def noDispatchServer : ServerCalls :=
  { server none with execute_query := fun _ _ _ => .not_dispatched }
private def ports (results : Option (List (Option QueryRows))) (dispatched := true) : LoadPorts where
  capture := fun _ => .ok ⟨changes, some batch.coveredPaths⟩
  commit := fun transaction =>
    if admitsDbSql (admissionFor transaction) openingAdmission opening then
      (write_on_server exchange (if dispatched then server results else noDispatchServer)
        transaction).receipt_only
    else { result := .error ⟨.invalid_input "C209/C202 admission rejected C211 transaction", []⟩ }

private def complete : List (Option QueryRows) :=
  some ⟨[⟨"finished", "BOOLEAN"⟩], [[Lean.Json.bool true]]⟩ ::
    List.replicate staged.rest.length none

/-- The C209 solution checks all six correlated result slots before its actual
    receipt-only projection reaches C211. Missing slots are unknown, not a
    successful staging receipt and not a confirmed failure marker. -/
example :
    let done := commit_staging (ports (some complete)) projectDb request "trace" changes
    let incomplete := commit_staging (ports (some [])) projectDb request "trace" changes
    let lost := commit_staging (ports none) projectDb request "trace" changes
    let undispatched := commit_staging (ports none false) projectDb request "trace" changes
    let after := record_confirmed_failure (ports (some [])) projectDb request "trace" incomplete
    done.result.isOk = true ∧ done.confirmed_effects.length == 1 ∧
      incomplete.is_unknown = true ∧ incomplete.confirmed_effects.isEmpty = true ∧
      lost.is_unknown = true ∧ lost.confirmed_effects.isEmpty = true ∧
      undispatched.is_unknown = false ∧ undispatched.confirmed_effects.isEmpty = true ∧
      (match undispatched.result with
       | .error errors => match errors.first with
         | .internal_error (.database .server_unavailable) _ => true
         | _ => false
       | _ => false) = true ∧
      after.is_unknown = true ∧ after.confirmed_effects.isEmpty = true ∧
      (match incomplete.result, after.result with
       | .error before, .error later => before.to_list.length == later.to_list.length
       | _, _ => false) = true ∧
      after.warnings.length == incomplete.warnings.length := by decide +native

end C211DatabaseAlignmentChecks
