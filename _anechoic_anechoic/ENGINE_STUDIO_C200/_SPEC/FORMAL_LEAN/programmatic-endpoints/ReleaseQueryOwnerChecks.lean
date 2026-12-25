import ReleaseQueryOwnerSolution

namespace Anechoic.Programmatic.Endpoint.ReleaseQuery

private def scope : Scope := ⟨"project", "runtime", "instance"⟩
private def basis : WorkbenchRunBasis := ⟨scope, "exchange", "data-1"⟩
private def binding : QueryReadBinding := ⟨scope, "credential", ⟨"project-db", "storage-pin"⟩, basis.dataPin⟩
private def arguments : Value := .object [("sql", .text "SELECT 1"), ("result_format", .text "json_matrix")]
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

private def failure : QueryOutcome :=
  ⟨scope, basis.run, ⟨.failed ⟨.sql, "query_failed", "Query failed"⟩, by decide⟩⟩

#guard matchesQueryRead input basis binding native
#guard !matchesQueryRead input basis binding { native with credentialRef := "wrong" }
#guard !matchesQueryRead input basis binding { native with
    sqlAdmission := admission (.query "conn" ⟨"SELECT 2", "no-params"⟩) basis.run }
#guard !matchesQueryRead input basis binding { native with opening := { native.opening with
    connection := { native.opening.connection with instanceId := "other" } } }
#guard !matchesQueryRead input basis binding { native with
    sqlAdmission := admission (.transaction "conn" "commit" [⟨"SELECT 1", "no-params"⟩]) basis.run }
#guard !matchesQueryRead input { basis with dataPin := "stale" } binding native

private def run (execute : DatabaseCall → Option NativeQueryReply) : TypedReply :=
  solveQueryOwner binding native basis execute "trace" input

#guard match run (fun call => some ⟨call, .failedWithoutEffects, failure⟩) with
  | .ok result => replyKind result.reply.val == .failed
  | _ => false

#guard match run (fun call => some ⟨{ call with invocationId := "foreign" }, .failedWithoutEffects, failure⟩) with
  | .error (.internal_error (.outcome_unknown "exchange") "trace") => true
  | _ => false

#guard (witness 32 admittedQuery.output).any fun raw =>
  let payload := match raw with
    | .object fields => .object (("query_id", .text "result") :: fields.filter (fun f => f.1 != "query_id"))
    | other => other
  if valid : acceptsReply admittedQuery (.succeeded payload) then
    let owner : QueryOutcome := ⟨scope, basis.run, ⟨.succeeded payload, valid⟩⟩
    (match run (fun call => some ⟨call, .queried, owner⟩) with
     | .ok result => replyKind result.reply.val == .succeeded
     | _ => false) &&
    (match run (fun call => some ⟨call, .failedWithoutEffects, owner⟩) with
     | .error (.internal_error (.outcome_unknown "exchange") "trace") => true
     | _ => false)
  else false

#guard match solveQueryOwner binding { native with credentialRef := "wrong" } basis (fun _ => none) "trace" input with
  | .error (.invalid_input _) => true
  | _ => false

#guard match run (fun _ => none) with
  | .error (.internal_error (.outcome_unknown "exchange") "trace") => true
  | _ => false

end Anechoic.Programmatic.Endpoint.ReleaseQuery
