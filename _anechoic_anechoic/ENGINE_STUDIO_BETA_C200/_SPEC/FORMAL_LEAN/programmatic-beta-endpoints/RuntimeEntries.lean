import EntryManifest

namespace Anechoic.Programmatic.Endpoint

def runtimeEntries : List EndpointDeclaration := [
  ⟨admit_project, "Bind one Project to its admitted Runtime.",
    [.bindProject, .useInstalledSettings, .checkAdmittedGrant]⟩,
  ⟨start_project, "Start the Project and publish bootstrap readiness.",
    [.bindExactScope, .loadShippedModel, .supervise, .checkReceipts]⟩,
  ⟨stop_project, "Settle shutdown of the admitted serving Runtime.",
    [.bindExactScope, .supervise, .checkReceipts]⟩,
  ⟨attach_shared_watcher, "Give a Loader the Project watcher for its subscription.",
    [.bindExactScope, .subscribeWatcher]⟩,
  ⟨dispatch_processor, "Start one queued Processor invocation on pinned inputs.",
    [.bindExactScope, .resolveActiveBasis, .manageQueue, .checkReceipts]⟩,
  ⟨find_pending_formal_work, "Find work from changes to formal section hashes.",
    [.bindExactScope, .readDataSnapshot, .manageQueue]⟩,
  ⟨activate_formal_basis, "Activate the compatible Model, Structure, and Architecture.",
    [.bindExactScope, .checkReceipts, .resolveActiveBasis]⟩,
  ⟨reload_project_manifest, "Accept committed Project Manifest settings for the serving Project.",
    [.bindExactScope, .readDataSnapshot, .checkReceipts]⟩,
  ⟨request_data_rebuild, "Dispatch one registered data rebuild target.",
    [.bindExactScope, .rebuildNamedData, .manageQueue, .checkReceipts]⟩,
  ⟨project_readiness, "Report whether the serving Project has reached readiness.",
    [.bindExactScope, .checkReceipts]⟩]

def storageEntries : List EndpointDeclaration := [
  ⟨create_database, "Provision a new database at the admitted target.",
    [.checkAdmittedGrant, .createDb, .checkReceipts]⟩,
  ⟨open_database, "Open the admitted database with the selected access mode.",
    [.checkAdmittedGrant, .openDb, .bindDatabaseHandle]⟩,
  ⟨execute_query, "Execute admitted SQL and return the database outcome.",
    [.checkAdmittedGrant, .bindDatabaseHandle, .executeSql, .settleSql]⟩,
  ⟨open_read, "Give an admitted DB client a read-only handle.",
    [.checkAdmittedGrant, .openDb, .bindDatabaseHandle]⟩,
  ⟨open_write, "Give an admitted DB client a read/write handle.",
    [.checkAdmittedGrant, .openDb, .bindDatabaseHandle]⟩,
  ⟨read_sql, "Run one scoped read through the DB Adapter.",
    [.checkAdmittedGrant, .bindDatabaseHandle, .dispatchSql, .settleSql]⟩,
  ⟨write_sql, "Run an owned ordered write batch through the DB Adapter.",
    [.checkAdmittedGrant, .bindDatabaseHandle, .dispatchSql, .settleSql]⟩,
  ⟨provision_database, "Forward authorized database creation to the DB Server.",
    [.checkAdmittedGrant, .dispatchToOwner, .settleOwnerReply]⟩,
  ⟨open_file_read, "Give an admitted client read-only Project file access.",
    [.bindExactScope, .checkAdmittedGrant]⟩,
  ⟨open_file_write, "Give an admitted Tool read/write Project file access.",
    [.bindExactScope, .checkAdmittedGrant]⟩,
  ⟨find_files, "Enumerate the files admitted by the handle and selector.",
    [.bindExactScope, .checkAdmittedGrant, .lookUpFiles]⟩,
  ⟨read_file, "Read the exact admitted Project file.",
    [.bindExactScope, .checkAdmittedGrant, .captureFiles]⟩,
  ⟨apply_file_effects, "Apply and confirm the admitted file mutations.",
    [.bindExactScope, .verifyPreconditions, .applyFileEffects, .confirmReadBack]⟩,
  ⟨db_server_health, "Report DB Server readiness to Engine Runtime.", [.readMetadata]⟩]

end Anechoic.Programmatic.Endpoint
