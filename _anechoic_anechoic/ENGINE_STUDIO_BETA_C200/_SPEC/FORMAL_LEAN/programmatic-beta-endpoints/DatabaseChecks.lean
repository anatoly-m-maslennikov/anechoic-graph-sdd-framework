import DbAdapter

namespace Anechoic.Programmatic.Endpoint

private def testDb : DatabaseTarget := ⟨"project-db", "storage-pin"⟩

private def testSql (text : String) : SqlCommand := ⟨text, "parameters-pin"⟩

private def dbAdmission (caller : Component) (operation : DatabaseOperation)
    (invocationId : String) : DatabaseAdmission :=
  let scope : Scope := ⟨"project", "runtime", "instance"⟩
  let accessScope : AccessScope :=
    ⟨scope.project, scope.runtime, scope.instanceId, caller, "local-database", "workflow-step"⟩
  let access := operation.access
  let call : DatabaseCall := ⟨invocationId, testDb, ⟨accessScope, .dbAdapter, access⟩, operation⟩
  let (adapter, server) := dbRoutes operation
  ⟨call, scope, caller, .component .dbAdapter, ⟨scope, .component caller, .dbAdapter, adapter.name⟩,
    ⟨scope, .component .dbAdapter, .dbServer, server.name⟩,
    ⟨⟨accessScope, .dbAdapter, access, .rw⟩, testDb, [], []⟩, none⟩

private def openingFor (admission : DatabaseAdmission) (mode : Mode) : DatabaseOpening :=
  let scope := admission.call.request.scope
  ⟨admission.call, ⟨"conn", admission.call.database, scope.project, scope.runtime, scope.instanceId,
    scope.caller, mode⟩⟩

private def readAdmission : DatabaseAdmission :=
  dbAdmission .workbench (.query "conn" (testSql "SELECT * FROM duckdb_tables()")) "read"

private def readOpening : DatabaseAdmission :=
  dbAdmission .workbench (.openConnection .ro) "open-ro"

private def directWrite : DatabaseAdmission :=
  dbAdmission .workbench (.transaction "conn" "commit"
    [testSql "CREATE TABLE local_duckdb_sql (id INTEGER)"]) "write"

private def writeOpening : DatabaseAdmission :=
  dbAdmission .workbench (.openConnection .rw) "open-rw"

private def internalBatchAdmission : DatabaseAdmission :=
  let base := dbAdmission .processors (.transaction "conn" "batch"
    [testSql "CREATE TABLE stg_atoms (id INTEGER)",
     testSql "INSERT INTO stg_atoms VALUES (1)",
     testSql "DELETE FROM stg_atoms WHERE id = 1"]) "internal-batch"
  let scope := { base.call.request.scope with operation := "materialize_current_hashes" }
  let call := { base.call with request := { base.call.request with scope := scope } }
  let grant := { base.databaseGrant with authority := { base.databaseGrant.authority with scope := scope } }
  { base with
    call := call
    databaseGrant := grant
    internalBatch := some ⟨.processors, scope, testDb, "materialize_current_hashes"⟩ }

private def internalOpening : DatabaseAdmission :=
  dbAdmission .processors (.openConnection .rw) "open-internal"

example : implementationLanguage .dbServer = some .rust ∧
    permitsWork .dbServer .compileModelAndTemplates = false ∧
    permitsWork .dbServer .publishAsIsGraph = false ∧
    permitsWork .dbServer .retainedResults = false ∧
    dbServerEndpoints.all (fun spec =>
    spec.callers == [if spec.name == "health" then .component .engineRuntime else .component .dbAdapter] &&
    spec.route == .internal &&
    !permitsPrincipal spec (.component .mcp) && !permitsPrincipal spec (.component .iweConsole) &&
    !permitsPrincipal spec .agent && !permitsPrincipal spec .operator) = true := by decide

example :
    let provisioning := dbAdmission .engineRuntime .provision "create"
    admitsDbProvision provisioning = true ∧
    admitsDbProvision (dbAdmission .processors .provision "other-create") = false ∧
    admitsDbProvision { provisioning with call := { provisioning.call with
      database := { testDb with storageId := "other" } } } = false ∧
    admitsDbOpen (dbAdmission .engineRuntime (.openConnection .rw) "open") = true ∧
    admitsDbOpen (dbAdmission .engineRuntime (.openConnection .ro) "open") = true := by decide

example :
    let opening := openingFor readOpening .ro
    admitsDbOpening readOpening opening = true ∧
    admitsDbOpening readOpening (openingFor readOpening .rw) = false ∧
    admitsDbOpening readOpening { opening with invocation := writeOpening.call } = false ∧
    admitsDbOpening readOpening { opening with connection := { opening.connection with
      database := { testDb with name := "other" } } } = false := by decide

/-- Local DuckDB SQL is admitted by grants and the native opening, not by an
    object inventory or a caller-supplied footprint. Syntax remains DuckDB's
    responsibility at execution. -/
example :
    let opening := openingFor readOpening .ro
    let operation := DatabaseOperation.transaction "conn" "engine-checked"
      [testSql "DuckDB validates this SQL"]
    let engineChecked := { directWrite with call := { directWrite.call with operation := operation } }
    admitsDbSql readAdmission readOpening opening = true ∧
    admitsDbSql directWrite writeOpening (openingFor writeOpening .rw) = true ∧
    admitsDbSql engineChecked writeOpening (openingFor writeOpening .rw) = true := by decide +native

example :
    let opening := openingFor readOpening .ro
    let operation := DatabaseOperation.query "other-connection" (testSql "SELECT 1")
    let foreignHandle := { readAdmission with call := { readAdmission.call with operation := operation } }
    admitsDbSql { readAdmission with adapterGrant := readOpening.adapterGrant }
      readOpening opening = false ∧
    admitsDbSql { readAdmission with serverGrant := readOpening.serverGrant }
      readOpening opening = false ∧
    admitsDbSql { readAdmission with serverCaller := .component .apiBackend }
      readOpening opening = false ∧
    admitsDbSql { readAdmission with originalCaller := .apiBackend }
      readOpening opening = false ∧
    admitsDbSql { readAdmission with observedScope := { readAdmission.observedScope with
      instanceId := "other" } } readOpening opening = false ∧
    admitsDbSql foreignHandle readOpening opening = false ∧
    admitsDbSql readAdmission readOpening { opening with connection := { opening.connection with
      database := { testDb with storageId := "other" } } } = false ∧
    admitsDbSql readAdmission readOpening { opening with connection := { opening.connection with
      instanceId := "other" } } = false ∧
    admitsDbSql readAdmission readOpening { opening with connection := { opening.connection with
      caller := .processors } } = false := by decide +native

example :
    let writer := openingFor writeOpening .rw
    let reader := openingFor readOpening .ro
    admitsDbSql directWrite writeOpening writer = true ∧
    admitsDbSql directWrite readOpening reader = false ∧
    admitsDbSql directWrite writeOpening (openingFor writeOpening .ro) = false ∧
    admitsDbSql directWrite writeOpening { writer with connection := { writer.connection with
      handle := "other-connection" } } = false := by decide +native

example :
    let opened := openingFor writeOpening .rw
    let singleton := directWrite
    let emptyOp := DatabaseOperation.transaction "conn" "empty" []
    let multiOp := DatabaseOperation.transaction "conn" "multi"
      [testSql "CREATE TABLE first_local (id INTEGER)", testSql "CREATE TABLE second_local (id INTEGER)"]
    let empty := { directWrite with call := { directWrite.call with operation := emptyOp } }
    let directMulti := { directWrite with call := { directWrite.call with operation := multiOp } }
    admitsSqlInventory singleton = true ∧
    admitsDbSql singleton writeOpening opened = true ∧
    admitsSqlInventory empty = false ∧
    admitsDbSql empty writeOpening opened = false ∧
    admitsSqlInventory directMulti = false ∧
    admitsDbSql directMulti writeOpening opened = false := by decide +native

example :
    let opened := openingFor internalOpening .rw
    let unissued := { internalBatchAdmission with internalBatch := none }
    let scope := internalBatchAdmission.call.request.scope
    let ownerCap : InternalBatchCapability := ⟨.workbench, scope, testDb, "materialize_current_hashes"⟩
    let operationCap : InternalBatchCapability := ⟨.processors, scope, testDb, "caller_requested_batch"⟩
    let wrongOwner := { internalBatchAdmission with internalBatch := some ownerCap }
    let wrongOperation := { internalBatchAdmission with internalBatch := some operationCap }
    admitsInternalBatch internalBatchAdmission = true ∧
    admitsSqlInventory internalBatchAdmission = true ∧
    admitsDbSql internalBatchAdmission internalOpening opened = true ∧
    admitsInternalBatch unissued = false ∧
    admitsDbSql unissued internalOpening opened = false ∧
    admitsInternalBatch wrongOwner = false ∧
    admitsDbSql wrongOwner internalOpening opened = false ∧
    admitsInternalBatch wrongOperation = false ∧
    admitsDbSql wrongOperation internalOpening opened = false ∧
    namedInternalBatch .processors "materialize_current_hashes" = true ∧
    namedInternalBatch .workbench "materialize_current_hashes" = false := by decide +native

example :
    let call := internalBatchAdmission.call
    let opened := openingFor internalOpening .rw
    dispatchDbSql internalBatchAdmission internalOpening opened (.ready call) =
      some (.dispatched call) ∧
    dispatchDbSql internalBatchAdmission internalOpening opened (.dispatched call) = none ∧
    dispatchDbSql internalBatchAdmission internalOpening opened (.settled call .unknown) = none ∧
    observeDbOutcome (.dispatched call) call .committed = some (.settled call .succeeded) ∧
    observeDbOutcome (.dispatched call) call .rolledBack = some (.settled call .failed) ∧
    observeDbOutcome (.dispatched call) call .missingReply = some (.settled call .unknown) ∧
    observeDbOutcome (.dispatched call) { call with invocationId := "other" } .committed = none ∧
    observeDbOutcome (.settled call .failed) call .committed = none ∧
    dispatchDbLifecycle internalBatchAdmission (.ready call) = none ∧
    dispatchDbSql internalBatchAdmission internalOpening opened
      (.ready { call with invocationId := "different" }) = none ∧
    observeDbOutcome (.ready call) call .committed = none ∧
    observeDbOutcome (.dispatched call) call (.opened opened) = none := by decide +native

example :
    let call := readAdmission.call
    let create := dbAdmission .engineRuntime .provision "create"
    let openCall := readOpening.call
    observeDbOutcome (.dispatched call) call .queried = some (.settled call .succeeded) ∧
    observeDbOutcome (.dispatched call) call .failedWithoutEffects = some (.settled call .failed) ∧
    observeDbOutcome (.dispatched call) call .missingReply = some (.settled call .failed) ∧
    observeDbOutcome (.dispatched call) call .committed = none ∧
    observeDbOutcome (.dispatched openCall) openCall (.opened (openingFor readOpening .ro)) =
      some (.settled openCall .succeeded) ∧
    observeDbOutcome (.dispatched openCall) openCall (.opened (openingFor readOpening .rw)) = none ∧
    dispatchDbLifecycle create (.ready create.call) = some (.dispatched create.call) ∧
    observeDbOutcome (.dispatched create.call) create.call .provisioned =
      some (.settled create.call .succeeded) ∧
    observeDbOutcome (.dispatched create.call) create.call .missingReply =
      some (.settled create.call .unknown) := by decide

end Anechoic.Programmatic.Endpoint
