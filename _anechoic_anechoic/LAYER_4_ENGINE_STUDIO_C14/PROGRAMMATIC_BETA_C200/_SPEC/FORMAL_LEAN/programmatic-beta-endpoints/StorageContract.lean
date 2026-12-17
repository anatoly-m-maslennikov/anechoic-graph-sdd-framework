import DbAdapter
import ErrorPolicy
import LocalDatabase

namespace Anechoic.Programmatic.Endpoint

def isStorage (spec : Contract) : Bool :=
  [Component.dbAdapter, .dbServer].contains spec.owner

def storageContract (spec : Contract) : Contract :=
  if !isStorage spec then spec else
    let omitted := ["project", "runtime", "instance_id", "target", "operation",
      "authority_ref", "credential_ref"]
    let handleCall := [read_sql.name, write_sql.name, execute_query.name].contains spec.name
    let required := spec.input.required.filter fun (name, _) =>
      !omitted.contains name && !(handleCall && ["database", "storage_id"].contains name) &&
        !(isDatabaseCreation spec && name == "storage_id")
    let output :=
      if spec.owner == .dbServer && spec.name == open_database.name then
        .record (dbTargetFields ++
          [("invocation_id", .text), ("connection_id", .text), ("mode", dbMode)]) []
      else spec.output
    let callers := if dbSqlAdapter spec then components.map Principal.component else spec.callers
    { spec with input := { spec.input with required }, output, callers }

/-- A successful create or a cleanup failure can carry evidence of the same creation. -/
def acceptsCreationReply (spec : Contract) (invocation : String)
    (database : LocalDatabase.DatabasePath) (server : String) (reply : Reply) : Bool :=
  isDatabaseCreation spec && acceptsReply (storageContract spec) reply &&
    reply.payload.all fun receipt =>
      (do
        let path ← workbenchText receipt "database"
        let instance_id ← workbenchText receipt "server_instance"
        let created : LocalDatabase.CreatedDatabase := ⟨⟨path⟩, instance_id⟩
        return !invocation.isEmpty && workbenchText receipt "invocation_id" == some invocation &&
          created.matches database server).getD false

def accepts_db_adapter_error (spec : Contract) (call : DatabaseCall) (reply : Reply) : Bool :=
  spec.owner == .dbAdapter && spec.name == (dbRoutes call.operation).1.name && reply.payload.isNone &&
  acceptsReply (storageContract spec) reply &&
    reply.error.any fun error =>
      match error.fault with
      | .database (.database_unavailable database) => database == call.database
      | .database (.table_write_failed _ transaction_id) | .database (.commit_outcome_unknown transaction_id) =>
        match call.operation with
        | .transaction _ submitted _ => transaction_id == submitted
        | _ => false
      | _ => true

/-- RO uses the query path. RW uses a DuckDB transaction so a lost reply has unknown effects. -/
def admitsSql (openedHandle : String) (mode : Mode) (operation : DatabaseOperation) : Bool :=
  !openedHandle.isEmpty &&
    match operation with
    | .query handle statement => mode == .ro && handle == openedHandle && validSqlCommand statement
    | .transaction handle transactionId statements =>
      mode == .rw && handle == openedHandle && transactionId.toList.any (fun char => !char.isWhitespace) &&
        !statements.isEmpty && statements.all validSqlCommand
    | _ => false

end Anechoic.Programmatic.Endpoint
