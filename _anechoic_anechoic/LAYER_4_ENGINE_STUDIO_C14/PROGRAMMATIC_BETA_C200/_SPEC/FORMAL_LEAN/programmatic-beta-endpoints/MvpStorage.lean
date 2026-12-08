import DbAdapter

namespace Anechoic.Programmatic.Endpoint

def isMvpStorage (spec : Contract) : Bool :=
  [Component.dbAdapter, .dbServer].contains spec.owner

def mvpStorageContract (spec : Contract) : Contract :=
  if !isMvpStorage spec then spec else
    let omitted := ["project", "runtime", "instance_id", "target", "operation",
      "authority_ref", "credential_ref"]
    let handleCall := [read_sql.name, write_sql.name, execute_query.name].contains spec.name
    let required := spec.input.required.filter fun (name, _) =>
      !omitted.contains name && !(handleCall && ["database", "storage_id"].contains name)
    let output :=
      if spec.owner == .dbServer && spec.name == open_database.name then
        .record (dbTargetFields ++
          [("invocation_id", .text), ("connection_id", .text), ("mode", dbMode)]) []
      else spec.output
    { spec with input := { spec.input with required }, output }

/-- RO uses the query path. RW uses a DuckDB transaction so a lost reply has unknown effects. -/
def admitsMvpSql (openedHandle : String) (mode : Mode) (operation : DatabaseOperation) : Bool :=
  !openedHandle.isEmpty &&
    match operation with
    | .query handle statement => mode == .ro && handle == openedHandle && validSqlCommand statement
    | .transaction handle transactionId statements =>
      mode == .rw && handle == openedHandle && !transactionId.isEmpty &&
        !statements.isEmpty && statements.all validSqlCommand
    | _ => false

end Anechoic.Programmatic.Endpoint
