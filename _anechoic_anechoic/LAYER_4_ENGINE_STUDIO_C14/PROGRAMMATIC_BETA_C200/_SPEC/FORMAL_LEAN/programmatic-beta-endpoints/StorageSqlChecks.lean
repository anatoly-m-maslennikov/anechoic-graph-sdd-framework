import ReplyChecks
import DbAdapter

namespace Anechoic.Programmatic.Endpoint

def matchesExecutionPayload (call : DatabaseCall) (value : Value) : Bool :=
  workbenchText value "invocation_id" == some call.invocationId &&
    match call.operation with
    | .query .. => true
    | .transaction _ transactionId statements =>
      (workbenchField value "outcome").any fun outcome =>
        workbenchText outcome "transaction_id" == some transactionId &&
          match workbenchField outcome "results" with
          | some (.array results) => results.length == statements.length
          | _ => false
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

private def readValue : Value :=
  .object [("invocation_id", .text "read"), ("data",
    .object [("column_names", .array [.text "one"]), ("rows", .array [.array [.integer 1]])])]

private def txValue (invocation transaction : String) : Value :=
  .object [("invocation_id", .text invocation), ("outcome", .object
    [("transaction_id", .text transaction), ("settlement", .text "committed"),
      ("results", .array [.object [("column_names", .array []), ("rows", .array [])]])])]

private def lost : ExplicitError := ⟨.outcomeUnknown, "lost", "No commit receipt"⟩

example : acceptsSqlReply readCall readCall .queried (.succeeded readValue) = true ∧
    acceptsSqlReply readCall txCall .queried (.succeeded readValue) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded readValue) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "write" "tx")) = true ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "other" "tx")) = false ∧
    acceptsSqlReply txCall txCall .committed (.succeeded (txValue "write" "other")) = false ∧
    acceptsSqlReply txCall txCall .missingReply (.unknown lost) = true ∧
    acceptsSqlReply readCall readCall .missingReply (.unknown lost) = false := by decide

end Anechoic.Programmatic.Endpoint
