import StudioShapes
import DatabaseAuthority

namespace Anechoic.Programmatic.Endpoint

/-- The original component is a checked projection of Runtime-issued scope,
    not the authenticated transport peer (C209) or a self-issued authority. -/
def dbCallFields : List (String × Shape) := scopeFields ++
  [("invocation_id", .text), ("database", .text), ("storage_id", .text),
   ("target", .text), ("operation", .text), ("original_component", .text)]

def dbTargetFields : List (String × Shape) := [("database", .text), ("storage_id", .text)]

def dbMode : Shape := .enum ["RO", "RW"]

def isDatabaseCreation (spec : Contract) : Bool :=
  (spec.owner == .dbServer && spec.name == "create_database") ||
    (spec.owner == .dbAdapter && spec.name == "provision_database")

def creationReceiptShape : Shape :=
  .record [("invocation_id", .text), ("database", .text), ("server_instance", .text)] []

def create_database : Contract :=
  contract .dbServer "create_database" .createDatabase .internal [.component .dbAdapter]
    { required := dbCallFields ++ [("authority_ref", .text)] }
    creationReceiptShape
    [success [.database], failure [.conflict, .io], uncertainty]

def open_database : Contract :=
  contract .dbServer "open_database" .openDatabase .internal [.component .dbAdapter]
    { required := dbCallFields ++ [("authority_ref", .text), ("mode", dbMode)] }
    (.record (dbTargetFields ++ scopeFields ++
      [("invocation_id", .text), ("connection_id", .text), ("mode", dbMode), ("original_component", .text)]) [])
    [success, failure [.missing, .io]]

def queryReplyShape : Shape := .record [("invocation_id", .text), ("data", sqlData)] []

/-- Correlation of a decoded successful write receipt. Invocation, row shape,
    and number of results are checked separately. -/
def writeReceiptMatches (expectedConnection expectedTransaction actualConnection actualTransaction
    commitId settlement : String) : Bool :=
  actualConnection == expectedConnection && actualTransaction == expectedTransaction &&
    !commitId.isEmpty && settlement == "committed"

/-- A definite failure for a dispatched write requires all three identities.
    Incomplete or mismatching evidence cannot confirm rollback. -/
def writeFailureMatches (expectedInvocation expectedConnection expectedTransaction : String)
    (invocation connection transaction : Option String) : Bool :=
  invocation == some expectedInvocation && connection == some expectedConnection &&
    transaction == some expectedTransaction

/-- One ordered slot per submitted statement. A non-row-producing statement has a
    null slot; a query returning zero rows still has column metadata in sqlData. -/
def transactionReplyShape : Shape := .record
  [("invocation_id", .text), ("outcome", sqlCommitReceipt),
   ("results", .nonemptyArray (nullable sqlData))] []

def sqlExecutionShape : Shape := .alternatives [
  .record [("kind", .literal "read"), ("statement", sqlStatement)] [],
  .record [("kind", .literal "transaction"), ("transaction_id", .text),
    ("statements", .nonemptyArray sqlStatement)] []]

def execute_query : Contract :=
  contract .dbServer "execute_query" .executeSql .internal [.component .dbAdapter]
    { required := dbCallFields ++ [("authority_ref", .text), ("connection_id", .text),
        ("execution", sqlExecutionShape)] }
    (.alternatives [queryReplyShape, transactionReplyShape])
    [success [.database], failure [.sql, .io], uncertainty]

def db_server_health : Contract :=
  contract .dbServer "health" .dbServerHealth .internal [.component .engineRuntime]
    {} (.record [("ready", .boolean), ("server_instance", .text)] []) [success, failure [.io]]

def dbServerEndpoints : List Contract := [create_database, open_database, execute_query, db_server_health]

/-- The generic SQL response is refined by the admitted request variant. -/
def executionReplyShape : DatabaseOperation → Option Shape
  | .query .. => some queryReplyShape
  | .transaction .. => some transactionReplyShape
  | _ => none

/-- Trusted observations from the single dispatch name the same exact invocation.
    A rollback establishes that the transaction published no effects.
    A missing commit reply leaves its durable outcome unknown. -/
inductive DbObservation where
  | provisioned | opened (opening : DatabaseOpening) | queried | committed | rolledBack
  | failedWithoutEffects | missingReply
  deriving DecidableEq, Repr

def classifyDbOutcome (call observed : DatabaseCall) (effect : DbObservation) : Option ResultKind :=
  if observed != call then none
  else
    match call.operation, effect with
    | .provision, .provisioned | .query .., .queried | .transaction .., .committed =>
      some .succeeded
    | .openConnection _, .opened opening =>
      if verifiesOpening call opening then some .succeeded else none
    | .transaction .., .rolledBack | _, .failedWithoutEffects => some .failed
    | .provision, .missingReply | .transaction .., .missingReply => some .unknown
    | .openConnection _, .missingReply | .query .., .missingReply => some .failed
    | _, _ => none

inductive DbAttempt where
  | ready (call : DatabaseCall)
  | dispatched (call : DatabaseCall)
  | settled (call : DatabaseCall) (kind : ResultKind)
  deriving DecidableEq, Repr

/-- The Runtime keeps the phase for this invocation. Only a ready attempt can reach the DB. -/
def dispatchDbAttempt (call : DatabaseCall) : DbAttempt → Option DbAttempt
  | .ready expected => if expected == call then some (.dispatched call) else none
  | _ => none

def observeDbOutcome (state : DbAttempt) (observed : DatabaseCall)
    (effect : DbObservation) : Option DbAttempt :=
  match state with
  | .dispatched call => (classifyDbOutcome call observed effect).map (DbAttempt.settled call)
  | _ => none

end Anechoic.Programmatic.Endpoint
