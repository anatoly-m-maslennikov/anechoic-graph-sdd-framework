import DbAdapter

/-! Deterministic settlement inputs for a controlled, benign transaction rollback fixture.
    These are transport observations, not authorization to execute SQL or retry a write. -/
namespace C202SettlementCases

open Lean Anechoic.Programmatic Anechoic.Programmatic.Endpoint

inductive IdentityVariant where
  | match | missing | foreign
  deriving DecidableEq, Repr

inductive Response where
  | abort | unknown | drop
  deriving DecidableEq, Repr

structure Case where
  name : String
  response : Response
  invocation : IdentityVariant
  connection : IdentityVariant
  transaction : IdentityVariant
  deriving DecidableEq, Repr

private def invocationId := "controlled-rollback-invocation"
private def connectionId := "controlled-rollback-connection"
private def transactionId := "controlled-rollback-transaction"

private def call : DatabaseCall :=
  ⟨invocationId, ⟨"fixture-db", "fixture-storage"⟩,
    ⟨⟨"fixture-project", "fixture-runtime", "fixture-instance", .workbench,
      "fixture-target", "write_sql"⟩, .dbAdapter, .dbWrite⟩,
    .transaction connectionId transactionId [⟨"fixture-controlled-rollback", "fixture-parameters"⟩]⟩

private def variants : List (String × IdentityVariant × IdentityVariant × IdentityVariant) := [
  ("match", .match, .match, .match),
  ("missing_invocation", .missing, .match, .match),
  ("foreign_invocation", .foreign, .match, .match),
  ("missing_connection", .match, .missing, .match),
  ("foreign_connection", .match, .foreign, .match),
  ("missing_transaction", .match, .match, .missing),
  ("foreign_transaction", .match, .match, .foreign)
]

private def cases : List Case :=
  ([Response.abort, Response.unknown].flatMap fun response =>
    variants.map fun (suffix, invocation, connection, transaction) =>
      ⟨(if response == .abort then "transaction_aborted_" else "commit_outcome_unknown_") ++ suffix,
        response, invocation, connection, transaction⟩) ++
    [⟨"dropped_reply", .drop, .missing, .missing, .missing⟩]

private def observedId (expected : String) : IdentityVariant → Option String
  | .match => some expected
  | .missing => none
  | .foreign => some ("foreign-" ++ expected)

private def identityMatches (c : Case) : Bool :=
  writeFailureMatches invocationId connectionId transactionId
    (observedId invocationId c.invocation) (observedId connectionId c.connection)
    (observedId transactionId c.transaction)

/-- A matching abort is trusted rollback evidence; a status reporting unknown or a
    dropped reply cannot confirm either commit or rollback. Invalid identity never
    upgrades an abort to trusted evidence. -/
private def verdict (c : Case) : Option String := do
  let dispatched ← dispatchDbAttempt call (.ready call)
  let effect := if c.response == .abort && identityMatches c then
    DbObservation.rolledBack else DbObservation.missingReply
  let kind ← classifyDbOutcome call call effect
  let settled ← observeDbOutcome dispatched call effect
  if settled != .settled call kind || dispatchDbAttempt call settled != none then none
  match kind with
  | .failed => some "confirmed_abort"
  | .unknown => some "outcome_unknown"
  | _ => none

private def variantName : IdentityVariant → String
  | .match => "match"
  | .missing => "missing"
  | .foreign => "foreign"

private def responseName : Response → String
  | .abort => "abort"
  | .unknown => "unknown"
  | .drop => "drop"

private def jsonCase (c : Case) : Option Json := do
  let expected ← verdict c
  return Json.mkObj [
    ("name", .str c.name), ("response", .str (responseName c.response)),
    ("invocation", .str (variantName c.invocation)),
    ("connection", .str (variantName c.connection)),
    ("transaction", .str (variantName c.transaction)),
    ("expected", .str expected), ("attempts", toJson (1 : Nat))]

private def validCases : Bool :=
  cases.length == 15 && (cases.map (·.name)).eraseDups.length == cases.length &&
    cases.all (fun c =>
      (c.response == .drop && c.name == "dropped_reply" || c.response != .drop) &&
      (identityMatches c == (c.response != .drop && c.invocation == .match &&
        c.connection == .match && c.transaction == .match)) &&
      verdict c == some (if c.response == .abort && identityMatches c then
        "confirmed_abort" else "outcome_unknown")) &&
    (dispatchDbAttempt call (.ready call) == some (.dispatched call)) &&
    (dispatchDbAttempt call (.dispatched call) == none)

#guard validCases

-- Authorization probes start the server with a single candidate owner grant;
-- they do not dispatch SQL. Positive and negative verdicts come from the
-- same component-access and named-batch rules as admission.
private def callerCase (owner : Component) (access : Access) (operation : String) (batch : Bool) : Json :=
  let mode := if access == .dbProvision then "PROVISION" else if access == .dbRead then "RO" else "RW"
  Json.mkObj [("original_component", .str (componentId owner)), ("mode", .str mode),
    ("operation", .str operation), ("internal_batch", toJson batch),
    ("expected", toJson (permitsCaller owner access && (!batch ||
      (access == .dbWrite && namedInternalBatch owner operation))))]

private def callerCases : List Json := [
  callerCase .engineRuntime .dbProvision "provision_database" false,
  callerCase .anechoicLoader .dbProvision "provision_database" false,
  callerCase .apiBackend .dbRead "read_sql" false,
  callerCase .apiBackend .dbWrite "write_sql" false,
  callerCase .anechoicLoader .dbWrite "load_anechoic" true,
  callerCase .processors .dbWrite "load_anechoic" true,
  callerCase .processors .dbWrite "prepare_schema" true,
  callerCase .anechoicLoader .dbWrite "prepare_schema" true,
  callerCase .atomProjection .dbWrite "prepare_schema" true,
  callerCase .projectModel .dbWrite "prepare_schema" true,
  callerCase .projectModel .dbWrite "bootstrap_model" true,
  callerCase .engineRuntime .dbWrite "prepare_schema" true,
  callerCase .anechoicLoader .dbRead "load_anechoic" true]

private def document : Option Json := do
  if !validCases then none else
  let rows ← cases.mapM jsonCase
  return Json.mkObj [("schema", .str "c202-c209-settlement-cases/v2"),
    ("cases", toJson rows), ("caller_grants", toJson callerCases)]

end C202SettlementCases

open C202SettlementCases

/-- The sole runtime input is the output path; fixture values are compiled in. -/
def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected exactly one output path")
  if path.isEmpty then throw (IO.userError "output path must not be empty")
  let some value := document | throw (IO.userError "settlement case self-check failed")
  IO.FS.writeFile path (value.compress ++ "\n")
