import CanonExecutionMode

namespace Anechoic.Programmatic.Endpoint.CanonExecutionMode

private def files : Transport := .files "workspace"
private def db : Transport := .database "project" "runtime" "database"

#guard admits .bootstrapFiles ⟨files, files⟩ && admits .regularDatabase ⟨db, db⟩
#guard !admits .bootstrapFiles ⟨db, db⟩ && !admits .regularDatabase ⟨files, files⟩
#guard [Mode.bootstrapFiles, .regularDatabase].all fun mode =>
  !admits mode ⟨files, db⟩ && !admits mode ⟨db, files⟩
#guard !admits .bootstrapFiles ⟨files, .files "foreign"⟩ &&
  !admits .regularDatabase ⟨db, .database "project" "foreign" "database"⟩ &&
  !admits .regularDatabase ⟨db, .database "project" "runtime" "foreign"⟩
#guard !admits .bootstrapFiles ⟨.files " ", .files " "⟩
#guard [(.bootstrapFiles, files), (.regularDatabase, db)].all fun (mode, transport) =>
  let route : Route := ⟨transport, transport⟩
  admitsPipeline mode [(.model, route), (.structure, route), (.formalSpec, route)] &&
    !admitsPipeline mode [(.model, route), (.formalSpec, route)] &&
    !admitsPipeline mode [(.model, route), (.formalSpec, route), (.structure, route)]
#guard !admitsPipeline .bootstrapFiles
  [(.model, ⟨files, files⟩), (.structure, ⟨db, db⟩), (.formalSpec, ⟨files, files⟩)]
#guard CanonOwnedTables.builders.all fun builder =>
  (dbWrites .bootstrapFiles builder).isEmpty && dbWrites .regularDatabase builder == builder.tables
#guard CanonOwnedTables.builders.map dependencies == [[], [.model], [.model, .structure]]
#guard acceptsResult .bootstrapFiles .localArtifact && !acceptsResult .regularDatabase .localArtifact &&
  !acceptsResult .bootstrapFiles .databaseCommit && acceptsResult .regularDatabase .databaseCommit &&
  !acceptsResult .bootstrapFiles .unknownDatabaseCommit && acceptsResult .regularDatabase .unknownDatabaseCommit

end Anechoic.Programmatic.Endpoint.CanonExecutionMode
