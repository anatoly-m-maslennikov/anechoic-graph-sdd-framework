import DraftQueryRunOwnerSolution

namespace Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery

private def scope : Scope := ⟨"project", "runtime", "instance"⟩
private def basis : WorkbenchRunBasis := ⟨scope, "exchange", "data-1"⟩
private def binding : QueryReadBinding :=
  ⟨scope, "credential", ⟨"project-db", "storage-pin"⟩, basis.dataPin⟩
private def arguments : Value := .object [("sql", .text "SELECT 1")]
private def input : QueryRequest := ⟨scope, basis.run, ⟨arguments, by decide⟩⟩

private def admission (operation : DatabaseOperation) (id : String) : DatabaseAdmission :=
  let accessScope : AccessScope := ⟨scope.project, scope.runtime, scope.instanceId, .workbench, "database", "query_run"⟩
  let call : DatabaseCall := ⟨id, binding.database, ⟨accessScope, .dbAdapter, operation.access⟩, operation⟩
  let (adapter, server) := dbRoutes operation
  ⟨call, scope, .workbench, .component .dbAdapter,
    ⟨scope, .component .workbench, .dbAdapter, adapter.name⟩,
    ⟨scope, .component .dbAdapter, .dbServer, server.name⟩,
    ⟨⟨accessScope, .dbAdapter, operation.access, .ro⟩, binding.database, [], []⟩, none⟩

private def native : NativeRead :=
  let opened := admission (.openConnection .ro) "open"
  ⟨binding.credentialRef, opened,
    ⟨opened.call, ⟨"conn", binding.database, scope.project, scope.runtime, scope.instanceId, .workbench, .ro⟩⟩,
    admission (.query "conn" ⟨"SELECT 1", "no-params"⟩) basis.run⟩

private def receipt : CsvReceipt :=
  ⟨scope, basis.run, scope.project, ".anechoic_tmp/query_results/exchange.csv", "csv", true, true⟩
private def csvPort : CsvReceiptPort := ⟨fun _ _ => some receipt⟩
private def invalidCsvPort : CsvReceiptPort := ⟨fun _ _ => some { receipt with complete := false }⟩

#guard confirmsCompleteCsv binding basis.run receipt
#guard !confirmsCompleteCsv binding basis.run { receipt with selectedProject := "foreign" }
#guard !confirmsCompleteCsv binding basis.run { receipt with relativePath := ".anechoic_tmp/workbench/query_results/exchange.csv" }
#guard !confirmsCompleteCsv binding basis.run { receipt with confirmed := false }
#guard !confirmsCompleteCsv binding basis.run { receipt with complete := false }
#guard csvFixtureField "query.complete_csv" == some "csv_fixture"
#guard csvFixtureField "query.inline_read_only" == none

private def failed : QueryOutcome :=
  ⟨scope, basis.run, ⟨.failed ⟨.sql, "query_failed", "Query failed"⟩, by decide⟩⟩

#guard match solveDraftQueryOwner binding native basis
    (fun call => some ⟨call, .failedWithoutEffects, failed⟩) (fun _ => 1048576) csvPort "trace" input with
  | .ok outcome => replyKind outcome.reply.val == .failed
  | _ => false

#guard (witness 32 admittedQuery.output).any fun raw =>
  if valid : acceptsReply admittedQuery (.succeeded raw) then
    let success : QueryOutcome := ⟨scope, basis.run, ⟨.succeeded raw, valid⟩⟩
    match solveDraftQueryOwner binding native basis
        (fun call => some ⟨call, .queried, success⟩) (fun _ => 4096) csvPort "trace" input with
    | .ok outcome => match outcome.reply.val with
      | .succeeded (.object [("result_file", .object [("path", .text path), ("format", .text format)])]) =>
        path == receipt.relativePath && format == receipt.format
      | _ => false
    | _ => false
  else false

#guard (witness 32 admittedQuery.output).any fun raw =>
  if valid : acceptsReply admittedQuery (.succeeded raw) then
    let success : QueryOutcome := ⟨scope, basis.run, ⟨.succeeded raw, valid⟩⟩
    match solveDraftQueryOwner binding native basis
        (fun call => some ⟨call, .queried, success⟩) (fun _ => 4096) invalidCsvPort "trace" input with
    | .error (.internal_error (.delivery_failed "exchange") "trace") => true
    | _ => false
  else false

#guard match solveDraftQueryOwner binding native basis (fun _ => none)
    (fun _ => 0) csvPort "trace" input with
  | .error (.internal_error (.outcome_unknown "exchange") "trace") => true
  | _ => false

#guard match solveDraftQueryOwner binding { native with credentialRef := "wrong" } basis
    (fun _ => none) (fun _ => 0) csvPort "trace" input with
  | .error (.invalid_input _) => true
  | _ => false

end Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery
