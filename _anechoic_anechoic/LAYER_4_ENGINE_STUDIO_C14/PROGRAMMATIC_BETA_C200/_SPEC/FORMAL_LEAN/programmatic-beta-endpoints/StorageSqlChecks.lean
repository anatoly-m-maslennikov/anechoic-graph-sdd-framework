import ReplyChecks
import StorageContract

namespace Anechoic.Programmatic.Endpoint

def matchesExecutionPayload (call : DatabaseCall) (value : Value) : Bool :=
  workbenchText value "invocation_id" == some call.invocationId &&
    match call.operation with
    | .query .. => true
    | .transaction handle transactionId _ =>
      (workbenchField value "outcome").any fun outcome =>
        workbenchText outcome "connection_id" == some handle &&
          workbenchText outcome "transaction_id" == some transactionId &&
          (workbenchText outcome "commit_id").any (fun id => !id.isEmpty)
    | _ => false

/-- SQL reply shape and outcome must answer the exact admitted execution variant. -/
def acceptsSqlReply (call observed : DatabaseCall) (effect : DbObservation) (reply : Reply) : Bool :=
  (executionReplyShape call.operation).any fun output =>
    classifyDbOutcome call observed effect == some (replyKind reply) &&
      acceptsReply execute_query reply && reply.payload.all (fun value => conforms 32 output value && matchesExecutionPayload call value)

example : (dbServerEndpoints.filter (·.work != .dbServerHealth)).map Contract.name =
    ["create_database", "open_database", "execute_query"] := by decide

example : ["execute_transaction", "startup_publication_commit", "atom_basis",
    "rebuild_publication_seal", "run", "lifecycle_catalog"].all
    (fun name => !permitsComponentEdge .dbAdapter .dbServer name) = true := by decide

example : conforms 32 sqlExecutionShape (.object [("kind", .text "transaction"),
    ("transaction_id", .text "tx"), ("statements", .array [])]) = false := by decide

example : conforms 32 sqlExecutionShape (.object [("kind", .text "read"),
    ("statement", .object [("sql", .text "SELECT 1")]),
    ("transaction_id", .text "tx")]) = false := by decide

private def readCall : DatabaseCall :=
  ⟨"read", ⟨"db", "storage"⟩, ⟨⟨"project", "runtime", "instance", .workbench,
    "published", "read"⟩, .dbAdapter, .dbRead⟩, .query "conn" ⟨"SELECT 1", "parameters"⟩⟩

private def txCall : DatabaseCall :=
  { readCall with invocationId := "write", operation := .transaction "conn" "tx" [⟨"INSERT INTO stg.atoms SELECT 1", "parameters"⟩] }

#guard ["", " ", "\t", " \t\n"].all fun blank =>
  !admitsSql "conn" .rw (.transaction "conn" blank [⟨"INSERT INTO stg.atoms SELECT 1", "parameters"⟩])

private def readValue : Value :=
  .object [("invocation_id", .text "read"), ("data",
    .object [("column_names", .array [.text "one"]), ("rows", .array [.array [.integer 1]])])]

private def txValue (invocation transaction : String) (connection := "conn") (commit := "commit")
    (extra : List (String × Value) := []) : Value :=
  .object [("invocation_id", .text invocation), ("outcome", .object
    ([("connection_id", .text connection), ("transaction_id", .text transaction),
      ("commit_id", .text commit), ("settlement", .text "committed")] ++ extra))]

private def lost : ExplicitError := ⟨.outcomeUnknown, "lost", "No commit receipt"⟩

example : acceptsSqlReply readCall readCall .queried (.succeeded readValue) = true ∧
    acceptsSqlReply readCall txCall .queried (.succeeded readValue) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded readValue) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "write" "tx")) = true ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "other" "tx")) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "write" "other")) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "write" "tx" "other")) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "write" "tx" "conn" "")) = false ∧
    acceptsSqlReply txCall txCall .missingReply (.unknown lost) = true ∧
    acceptsSqlReply readCall readCall .missingReply (.unknown lost) = false := by decide

#guard
  let receipt := txValue "write" "tx"
  let withResults := txValue "write" "tx" "conn" "commit"
    [("results", .array [.object [("column_names", .array []), ("rows", .array [])]])]
  acceptsReply (storageContract write_sql) (.succeeded receipt) &&
  !acceptsReply (storageContract write_sql) (.succeeded withResults) &&
  !acceptsSqlReply txCall txCall .committed (.succeeded withResults)

private def db_error (failure : DatabaseFailure) : ExplicitError :=
  ExplicitError.database failure "database trace"

#guard
    accepts_db_adapter_error read_sql readCall
      (.failed (db_error (.database_unavailable ⟨"db", "storage"⟩))) &&
    !accepts_db_adapter_error read_sql readCall
      (.failed (db_error (.database_unavailable ⟨"db", "other-storage"⟩))) &&
    accepts_db_adapter_error read_sql readCall
      (.failed (db_error (.table_read_failed ⟨"atom_processor", "mrt_atoms"⟩))) &&
    !accepts_db_adapter_error read_sql readCall
      (.failed (db_error (.table_read_failed ⟨"", "mrt_atoms"⟩))) &&
    accepts_db_adapter_error read_sql readCall
      (.failed (db_error (.unexpected_table_structure ⟨"atom_processor", "mrt_atoms"⟩
        ⟨"atom_id: VARCHAR", "atom_id: BIGINT"⟩))) &&
    !accepts_db_adapter_error read_sql readCall
      (.failed (db_error (.unexpected_table_structure ⟨"atom_processor", "mrt_atoms"⟩
        ⟨"atom_id: VARCHAR", "atom_id: VARCHAR"⟩)))

#guard
    accepts_db_adapter_error write_sql txCall
      (.failed (db_error (.table_write_failed ⟨"canon", "mrt_model"⟩ "tx"))) &&
    !accepts_db_adapter_error write_sql txCall
      (.failed (db_error (.table_write_failed ⟨"canon", "mrt_model"⟩ "other"))) &&
    accepts_db_adapter_error write_sql txCall (.unknown (db_error (.commit_outcome_unknown "tx"))) &&
    !accepts_db_adapter_error write_sql txCall (.unknown (db_error (.commit_outcome_unknown "other"))) &&
    !accepts_db_adapter_error write_sql txCall (.failed (db_error (.commit_outcome_unknown "tx"))) &&
    !accepts_db_adapter_error write_sql txCall (.unknown lost) &&
    !accepts_db_adapter_error read_sql txCall (.unknown (db_error (.commit_outcome_unknown "tx")))

#guard
  let create := fun invocation path server =>
    Value.object [("invocation_id", .text invocation), ("database", .text path),
      ("server_instance", .text server)]
  let cleanup : ExplicitError := ⟨.io, "create_cleanup_failed", "Native staging cleanup failed"⟩
  let exact := create "create" "/fixture/db" "server"
  [create_database, provision_database].all fun spec =>
    let accepts := acceptsCreationReply spec "create" ⟨"/fixture/db"⟩ "server"
    accepts (.succeeded exact) &&
    accepts (.failedWithValue exact cleanup) &&
    !accepts (.failed cleanup) &&
    !accepts (.unknown cleanup) &&
    !accepts (.failedWithValue exact { cleanup with code := "open_failed" }) &&
    !accepts (.failedWithValue (create "other" "/fixture/db" "server") cleanup) &&
    !accepts (.failedWithValue (create "create" "/fixture/other" "server") cleanup) &&
    !accepts (.failedWithValue (create "create" "/fixture/db" "other") cleanup)

#guard
  let cleanup : ExplicitError := ⟨.io, "create_cleanup_failed", "Native staging cleanup failed"⟩
  let receipt := Value.object [("invocation_id", .text "create"), ("database", .text "/fixture/db"),
    ("server_instance", .text "server")]
  !acceptsReply (storageContract open_write) (.failedWithValue receipt cleanup) &&
    !acceptsReply (storageContract write_sql) (.failedWithValue receipt cleanup)

#guard
  let adapter := storageContract open_write
  adapter.callers.contains (.component .atomLifecycle) &&
    permitsProviderPrincipal adapter (.component .atomLifecycle) &&
    !permitsComponentEdge .atomLifecycle .dbAdapter "open_write" &&
    permitsComponentEdge .atomLifecycle .dbAdapter "open_read" &&
    (storageContract provision_database).callers == [.component .engineRuntime]

end Anechoic.Programmatic.Endpoint
