import DbAdapter

namespace Anechoic.Programmatic.Endpoint

private def testDb : DatabaseTarget := ⟨"project-db", "storage-pin"⟩

private def testSql (text : String) : SqlCommand := ⟨text, "parameters-pin"⟩

private def dbAdmission (caller : Component) (operation : DatabaseOperation)
    (invocationId : String) (readable writable : List String := []) : DatabaseAdmission :=
  let scope : Scope := ⟨"project", "runtime", "instance"⟩
  let accessScope : AccessScope :=
    ⟨scope.project, scope.runtime, scope.instanceId, caller, "objects-policy", "workflow-step"⟩
  let access := operation.access
  let call : DatabaseCall := ⟨invocationId, testDb, ⟨accessScope, .dbAdapter, access⟩, operation⟩
  let (adapter, server) := dbRoutes operation
  ⟨call, scope, caller, .component .dbAdapter, ⟨scope, .component caller, .dbAdapter, adapter.name⟩,
    ⟨scope, .component .dbAdapter, .dbServer, server.name⟩,
    ⟨⟨accessScope, .dbAdapter, access, .rw⟩, testDb, readable, writable⟩, none⟩

private def withRoleAuthority (admission : DatabaseAdmission) (action : DataAction)
    (objects : List OwnedDbObject) : DatabaseAdmission :=
  let catalog : DataRoleCatalog := ⟨admission.call.database, "catalog-pin", objects⟩
  { admission with roleAuthority := some (catalog, ⟨admission.databaseGrant, catalog, action⟩) }

private def openingFor (admission : DatabaseAdmission) (mode : Mode) : DatabaseOpening :=
  let scope := admission.call.request.scope
  ⟨admission.call, ⟨"conn", admission.call.database, scope.project, scope.runtime, scope.instanceId,
    scope.caller, mode⟩⟩

private def readAdmission : DatabaseAdmission :=
  withRoleAuthority
    (dbAdmission .workbench (.query "conn" (testSql "SELECT * FROM biz.published"))
      "read" ["biz.published", "published.input"]) .read
    [⟨"biz.published", .atomProjection, true⟩, ⟨"published.input", .manifestTables, true⟩]

private def readOpening : DatabaseAdmission :=
  dbAdmission .workbench (.openConnection .ro) "open-ro"

private def readInspection (opening : DatabaseOpening) : SqlInspection :=
  ⟨readAdmission.call, opening.connection, [⟨.readOnly, ["biz.published", "published.input"], []⟩]⟩

private def writeAdmission : DatabaseAdmission :=
  withRoleAuthority
    (dbAdmission .processors
      (.transaction "conn" "commit"
        [testSql "CREATE VIEW mrt.current_hashes AS SELECT hash(identity) FROM stg.atoms",
         testSql "INSERT INTO ops.last_applied SELECT atom_id, section, hash, now() FROM mrt.current_hashes",
         testSql "DELETE FROM ops.last_applied WHERE atom_id = ?"])
      "write" ["stg.atoms", "mrt.current_hashes", "ops.last_applied"]
      ["mrt.current_hashes", "ops.last_applied"]) .publish
    [⟨"stg.atoms", .anechoicStage, false⟩, ⟨"mrt.current_hashes", .currentHashes, false⟩,
     ⟨"ops.last_applied", .lastApplied .processors, false⟩]

private def writeOpening : DatabaseAdmission :=
  dbAdmission .processors (.openConnection .rw) "open-rw"

private def writeInspection (opening : DatabaseOpening) : SqlInspection :=
  ⟨writeAdmission.call, opening.connection,
    [⟨.write, ["stg.atoms"], ["mrt.current_hashes"]⟩,
     ⟨.write, ["mrt.current_hashes"], ["ops.last_applied"]⟩,
     ⟨.write, ["ops.last_applied"], ["ops.last_applied"]⟩]⟩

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
      database := { testDb with name := "other" } } } = false ∧
    admitsDbSql readAdmission readOpening opening (readInspection opening) = true := by decide

example :
    let opening := openingFor readOpening .ro
    let inspection := readInspection opening
    admitsDbSql { readAdmission with adapterGrant := readOpening.adapterGrant }
      readOpening opening inspection = false ∧
    admitsDbSql { readAdmission with serverGrant := readOpening.serverGrant }
      readOpening opening inspection = false ∧
    admitsDbSql { readAdmission with serverCaller := .component .apiBackend }
      readOpening opening inspection = false ∧
    admitsDbSql { readAdmission with originalCaller := .apiBackend }
      readOpening opening inspection = false ∧
    admitsDbSql { readAdmission with observedScope := { readAdmission.observedScope with
      instanceId := "other" } } readOpening opening inspection = false ∧
    admitsDbSql readAdmission { readOpening with adapterGrant := readAdmission.adapterGrant }
      opening inspection = false := by decide

example :
    let opening := openingFor readOpening .ro
    let inspection := readInspection opening
    let otherSql := { readAdmission.call with operation := .query "conn" ⟨
      "SELECT * FROM biz.published", "other-parameters"⟩ }
    let otherHandle := { readAdmission.call with operation := .query "other" (
      testSql "SELECT * FROM biz.published") }
    admitsDbSql { readAdmission with call := otherSql } readOpening opening inspection = false ∧
    admitsDbSql { readAdmission with call := otherHandle } readOpening opening
      { inspection with invocation := otherHandle } = false ∧
    admitsDbSql readAdmission readOpening opening { inspection with connection :=
      { opening.connection with runtime := "other" } } = false ∧
    admitsDbSql readAdmission readOpening opening
      { inspection with footprints := [⟨.readOnly, ["stg.secret"], []⟩] } = false ∧
    admitsDbSql readAdmission readOpening opening
      { inspection with footprints := [⟨.readOnly, [], ["biz.published"]⟩] } = false ∧
    admitsDbSql readAdmission readOpening opening
      { inspection with footprints := [⟨.readOnly, [], []⟩, ⟨.write, [], ["biz.published"]⟩] } =
      false := by decide

example :
    let opening := openingFor writeOpening .rw
    let inspection := writeInspection opening
    let readOnlyConnection := dbAdmission .processors (.openConnection .ro) "open-ro"
    let ro := openingFor readOnlyConnection .ro
    admitsDbSql writeAdmission writeOpening opening inspection = true ∧
    admitsDbSql writeAdmission readOnlyConnection ro { inspection with connection := ro.connection } =
      false ∧
    admitsDbSql writeAdmission writeOpening opening { inspection with footprints :=
      [⟨.write, [], ["stg.atoms"]⟩, ⟨.readOnly, [], []⟩, ⟨.readOnly, [], []⟩] } = false ∧
    admitsDbSql writeAdmission writeOpening opening
      { inspection with footprints := inspection.footprints.drop 1 } = false := by decide

example :
    let roles : List (Component × DataRole) := [(.anechoicLoader, .anechoicStage),
      (.implementationLoader, .implementationStage), (.projectModel, .modelTemplates),
      (.projectStructure, .structureIdentity), (.architecture, .architecture),
      (.implementationAnalysis, .implementationAnalysis), (.atomProjection, .atomProjection),
      (.workbench, .workbenchState)]
    roles.all (fun (caller, role) =>
      let openDb := dbAdmission caller (.openConnection .rw) "open"
      let opened := openingFor openDb .rw
      let writeDb := withRoleAuthority
        (dbAdmission caller (.transaction "conn" "tx" [testSql "owner-issued SQL"])
          "write" [] ["owned.output"]) .publish [⟨"owned.output", role, false⟩]
      admitsDbSql writeDb openDb opened
        ⟨writeDb.call, opened.connection, [⟨.write, [], ["owned.output"]⟩]⟩) = true := by decide

example :
    let admits caller action kind :=
      let openDb := dbAdmission caller (.openConnection .rw) "open"
      let opened := openingFor openDb .rw
      let base := dbAdmission caller (.transaction "conn" "tx" [testSql "retention SQL"])
        "maintain" ["retained"] ["retained"]
      let scope := { base.call.request.scope with operation := "apply_retention" }
      let request := { base.call.request with scope := scope }
      let grant := { base.databaseGrant with authority := { base.databaseGrant.authority with scope := scope } }
      let scopedInput := { base with call := { base.call with request := request }, databaseGrant := grant }
      let call := withRoleAuthority scopedInput action [⟨"retained", .anechoicStage, false⟩]
      admitsDbSql call openDb opened
        ⟨call.call, opened.connection, [⟨kind, ["retained"], ["retained"]⟩]⟩
    admits .anechoicLoader .maintain .rowDelete = true ∧
    admits .processors .maintain .rowDelete = false ∧
    admits .implementationLoader .maintain .rowDelete = false ∧
    admits .anechoicLoader .maintain .write = false ∧
    admits .anechoicLoader .publish .rowDelete = false ∧
    admits .anechoicLoader .read .rowDelete = false := by decide

example :
    let openDb := dbAdmission .workbench (.openConnection .rw) "open"
    let opened := openingFor openDb .rw
    let base := dbAdmission .workbench (.transaction "conn" "tx" [testSql "write SQL"])
      "write" [] ["owned.output"]
    let inspection : SqlInspection := ⟨base.call, opened.connection, [⟨.write, [], ["owned.output"]⟩]⟩
    admitsDbSql base openDb opened inspection = false ∧
    admitsDbSql (withRoleAuthority base .publish [⟨"owned.output", .atomProjection, true⟩])
      openDb opened inspection = false ∧
    admitsDbSql (withRoleAuthority base .publish [⟨"owned.output", .workbenchState, false⟩,
      ⟨"owned.output", .atomProjection, true⟩]) openDb opened inspection = false := by decide

example :
    let check caller role published :=
      let openDb := dbAdmission caller (.openConnection .ro) "open"
      let opened := openingFor openDb .ro
      let query := withRoleAuthority (dbAdmission caller (.query "conn" (testSql "read SQL"))
        "read" ["selected"]) .read [⟨"selected", role, published⟩]
      admitsDbSql query openDb opened ⟨query.call, opened.connection, [⟨.readOnly, ["selected"], []⟩]⟩
    let openApi := dbAdmission .apiBackend (.openConnection .ro) "open"
    let opened := openingFor openApi .ro
    let constant := withRoleAuthority (dbAdmission .apiBackend (.query "conn" (testSql "SELECT 1")) "read") .read []
    admitsDbSql constant openApi opened ⟨constant.call, opened.connection, [⟨.readOnly, [], []⟩]⟩ = true ∧
    check .apiBackend .atomProjection true = true ∧ check .apiBackend .anechoicStage false = false ∧
    check .apiBackend .workbenchState false = false ∧
    check .workbench .workbenchState false = true ∧ check .workbench .anechoicStage false = false ∧
    [Component.projectModel, .projectStructure, .architecture].all
      (fun owner => check owner .anechoicStage false) = true := by decide

example :
    let opened := openingFor readOpening .ro
    let inspection := readInspection opened
    readAdmission.roleAuthority.any (fun (catalog, issued) =>
      let rebind roles := admitsDbSql { readAdmission with roleAuthority := some roles }
        readOpening opened inspection
      !rebind ({ catalog with identity := "other-catalog" }, issued) &&
      !rebind ({ catalog with database := { testDb with storageId := "other-db" } }, issued) &&
      !rebind (catalog, { issued with action := .publish }) &&
      !rebind (catalog, { issued with grant := { issued.grant with authority :=
        { issued.grant.authority with scope := { issued.grant.authority.scope with caller := .apiBackend } } } })) =
      true := by decide

example :
    let grant := readAdmission.databaseGrant
    [.transactionControl, .externalIo, .unclassified].all
      (fun kind => !permitsFootprint .dbRead grant ⟨kind, [], []⟩ &&
        !permitsFootprint .dbWrite grant ⟨kind, [], []⟩) = true := by decide

example :
    let call := writeAdmission.call
    let opened := openingFor writeOpening .rw
    dispatchDbSql writeAdmission writeOpening opened (writeInspection opened) (.ready call) =
      some (.dispatched call) ∧
    dispatchDbSql writeAdmission writeOpening opened (writeInspection opened) (.dispatched call) = none ∧
    dispatchDbSql writeAdmission writeOpening opened (writeInspection opened) (.settled call .unknown) =
      none ∧
    observeDbOutcome (.dispatched call) call .committed = some (.settled call .succeeded) ∧
    observeDbOutcome (.dispatched call) call .rolledBack = some (.settled call .failed) ∧
    observeDbOutcome (.dispatched call) call .missingReply = some (.settled call .unknown) ∧
    observeDbOutcome (.dispatched call) { call with invocationId := "other" } .committed = none ∧
    observeDbOutcome (.settled call .failed) call .committed = none ∧
    dispatchDbLifecycle writeAdmission (.ready call) = none ∧
    dispatchDbSql writeAdmission writeOpening opened (writeInspection opened)
      (.ready { call with invocationId := "different" }) = none ∧
    observeDbOutcome (.ready call) call .committed = none ∧
    observeDbOutcome (.dispatched call) call (.opened opened) = none := by decide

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
