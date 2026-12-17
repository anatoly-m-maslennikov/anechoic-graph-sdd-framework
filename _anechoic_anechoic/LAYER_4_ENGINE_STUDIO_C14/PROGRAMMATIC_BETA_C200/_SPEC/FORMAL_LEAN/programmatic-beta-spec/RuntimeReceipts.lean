import DataRoles
import FormalActivationInputs

namespace Anechoic.Programmatic

/-- Read from the installed Framework artifact by Engine Runtime at startup. -/
structure InstalledFramework where
  version : String
  bootstrapModel : String
  schemaVersion : String
  schemaObjects : List OwnedDbObject := []
  deriving DecidableEq, Repr

/-- Admission selects an existing DB or explicitly authorizes creation of a fresh target. -/
inductive StartupDatabase where
  | existing | fresh (provisionInvocationId : String)
  deriving DecidableEq, Repr

/-- Global Runtime settings can account for more than one Component in one scope. -/
structure ResourceEnvelope where
  scope : String
  members : List Component
  ramBytes : Nat
  diskBytes : Nat
  cpuMilliCores : Nat
  deriving DecidableEq, Repr

structure BootInput where
  scope : RuntimeScope
  frameworkVersion : String
  settings : String
  manifest : String
  shippedModel : String
  anechoicRoots : List String
  implementationRoots : List String
  database : DatabaseTarget
  dbInvocationId : String
  startupDatabase : StartupDatabase := .existing
  resourceEnvelopes : List ResourceEnvelope := []
  deriving DecidableEq, Repr

def BootInput.openingCall (boot : BootInput) : DatabaseCall :=
  ⟨boot.dbInvocationId, boot.database,
    ⟨⟨boot.scope.project, boot.scope.runtime, boot.scope.instanceId, .engineRuntime,
      boot.database.name, "open_read"⟩, .dbAdapter, .dbRead⟩,
    .openConnection .ro⟩

def BootInput.provisioningCall (boot : BootInput) : Option DatabaseCall :=
  match boot.startupDatabase with
  | .existing => none
  | .fresh invocationId =>
    some ⟨invocationId, boot.database,
      ⟨⟨boot.scope.project, boot.scope.runtime, boot.scope.instanceId, .engineRuntime,
        boot.database.name, "provision_database"⟩, .dbAdapter, .dbProvision⟩, .provision⟩

/-- Issued from the same admitted DB Server invocation after provisioning settles. -/
structure DatabaseProvisionCommit where
  invocation : DatabaseCall
  database : DatabaseTarget
  deriving DecidableEq, Repr

structure SchemaCommit where
  scope : RuntimeScope
  publisher : Component
  database : DatabaseTarget
  openingInvocationId : String
  schemaVersion : String
  tablesCommit : String
  openGrant : DatabaseGrant
  writer : DatabaseOpening
  sqlGrant : DatabaseGrant
  sql : DatabaseCall
  inspection : SqlInspection
  installed : List OwnedDbObject
  deriving DecidableEq, Repr

/-- The Framework package defines table ownership. SQL inspection and settlement
    come from the admitted DB Server execution. -/
def verifiesSchemaCommit (framework : InstalledFramework) (boot : BootInput)
    (reader : DatabaseOpening) (receipt : SchemaCommit) : Bool :=
  let catalog : DataRoleCatalog := ⟨boot.database, framework.schemaVersion, framework.schemaObjects⟩
  let writer := receipt.writer
  let scope := receipt.sql.request.scope
  let ids := framework.schemaObjects.map (·.id)
  let installedRoles := framework.schemaObjects.map (·.role)
  let required := [DataRole.anechoicStage, .implementationStage, .anechoicParseIssues,
    .implementationParseIssues, .manifestTables, .currentHashes, .modelTemplates, .structureIdentity,
    .architecture, .implementationAnalysis, .atomProjection, .workbenchState,
    .lastApplied .projectModel, .lastApplied .projectStructure, .lastApplied .architecture,
    .processorDiagnostics .projectModel, .processorDiagnostics .projectStructure, .processorDiagnostics .architecture]
  receipt.scope == boot.scope && receipt.publisher == .processors &&
    receipt.database == boot.database && receipt.openingInvocationId == reader.invocation.invocationId &&
    receipt.schemaVersion == framework.schemaVersion && !receipt.tablesCommit.isEmpty &&
    receipt.installed == framework.schemaObjects && required.all installedRoles.contains &&
    writer.invocation.operation == .openConnection .rw && writer.connection.mode == .rw &&
    writer.connection.handle != reader.connection.handle &&
    admitsDatabase receipt.openGrant writer.invocation && verifiesOpening writer.invocation writer &&
    scope.project == boot.scope.project && scope.runtime == boot.scope.runtime &&
    scope.instanceId == boot.scope.instanceId && scope.caller == .processors &&
    scope.operation == "prepare_schema" && receipt.sql.database == boot.database &&
    admitsDatabase receipt.sqlGrant receipt.sql && roleScopedGrant receipt.sqlGrant catalog .installSchema &&
    (match receipt.sql.operation with | .transaction .. => true | _ => false) &&
    matchesInspection receipt.sqlGrant receipt.sql writer.connection receipt.inspection &&
    fitsRoleInspection .installSchema receipt.inspection &&
    let written := (receipt.inspection.footprints.flatMap (·.writes)).eraseDups
    written.length == ids.length && ids.all written.contains

inductive Loader where
  | anechoic | implementation
  deriving DecidableEq, Repr

inductive ParserScope where
  | sourceFormat | implementationSchema
  deriving DecidableEq, Repr

def parserScope : Loader → ParserScope
  | .anechoic => .sourceFormat
  | .implementation => .implementationSchema

structure WatcherAdmission where
  scope : RuntimeScope
  id : String
  anechoicRoots : List String
  implementationRoots : List String
  deriving DecidableEq, Repr

def WatcherAdmission.roots (watcher : WatcherAdmission) : Loader → List String
  | .anechoic => watcher.anechoicRoots
  | .implementation => watcher.implementationRoots

inductive ChangeEffect where
  | created (path : String) | changed (path : String)
  | renamed (fromPath toPath : String) | removed (path : String)
  deriving DecidableEq, Repr

def ChangeEffect.paths : ChangeEffect → List String
  | .created path | .changed path | .removed path => [path]
  | .renamed fromPath toPath => [fromPath, toPath]

structure FormalInput where
  scope : RuntimeScope
  invocationId : String
  manifest : String
  anechoicGeneration : String
  hashes : FormalDeclaredHashes
  deriving DecidableEq, Repr

structure FormalReceipt where
  scope : RuntimeScope
  invocationId : String
  manifest : String
  anechoicGeneration : String
  publisher : Component
  output : String
  model : Option String := none
  structurePin : Option String := none
  deriving DecidableEq, Repr

def FormalReceipt.matches (receipt : FormalReceipt) (input : FormalInput)
    (owner : Component) (model structurePin : Option String) : Bool :=
  receipt.scope == input.scope && receipt.invocationId == input.invocationId &&
    receipt.manifest == input.manifest && receipt.anechoicGeneration == input.anechoicGeneration &&
    receipt.publisher == owner && !receipt.output.isEmpty &&
    receipt.model == model && receipt.structurePin == structurePin

structure FormalBasis where
  input : FormalInput
  model : String
  structurePin : String
  architecturePin : String
  deriving DecidableEq, Repr

inductive StagingPhase where
  | foreground | archiveComplete | continuous
  deriving DecidableEq, Repr

structure StagingReceipt where
  scope : RuntimeScope
  loader : Loader
  watcher : String
  generation : String
  previousGeneration : Option String
  coveredPaths : List String
  effects : List ChangeEffect
  parseIssues : List String
  phase : StagingPhase
  schemaBasis : Option FormalBasis := none
  coveredSince : Option String := none
  coveredThrough : Option String := none
  deriving DecidableEq, Repr

structure ForegroundReceipt where
  scope : RuntimeScope
  publisher : Component
  frameworkVersion : String
  model : String
  manifest : String
  anechoicGeneration : String
  publication : String
  deriving DecidableEq, Repr

structure ManifestCommit where
  scope : RuntimeScope
  publisher : Component
  previousManifest : String
  manifest : String
  anechoicGeneration : String
  tablesCommit : String
  deriving DecidableEq, Repr

structure ImplementationStart where
  scope : RuntimeScope
  watcher : String
  basis : FormalBasis
  coverageCursor : String
  deriving DecidableEq, Repr

namespace Endpoint

structure AtomProjectionRequest where
  scope : RuntimeScope
  jobId : String
  anechoicGeneration : String
  manifest : String
  model : String
  bootstrapVersion : Option String := none
  deriving DecidableEq, Repr

end Endpoint

end Anechoic.Programmatic
