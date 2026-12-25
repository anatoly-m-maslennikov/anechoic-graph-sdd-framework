import FormalSpecBackend
import SchemaDefinition

namespace FormalSpec.Api

inductive ImportPermission where
  | db_adapter (mode : AccessMode)
  | file_adapter (mode : AccessMode)
  | module (name : String)
  deriving DecidableEq

structure DatabaseAccess where
  ro : List String := []
  rw : List String := []
  request_effects : List DatabaseRequestEffect := []
  definitions : List SchemaDefinition := []

structure EndpointRef where
  owner : String
  name : String
  deriving DecidableEq

structure Access where
  imports : List ImportPermission := []
  calls : List EndpointRef := []
  db : DatabaseAccess := {}

def Access.valid (access : Access) : Bool :=
  (access.db.ro.isEmpty || access.imports.contains (.db_adapter .ro)) &&
  ((access.db.rw.isEmpty && access.db.definitions.isEmpty) || access.imports.contains (.db_adapter .rw)) &&
  access.imports.all (fun permission => match permission with
    | .module name => name.toList.any (fun char => !char.isWhitespace)
    | _ => true)

def Access.database_reads (access : Access) : List FormalSpec.Access :=
  access.db.ro.map (fun table => .db table .ro)

end FormalSpec.Api
