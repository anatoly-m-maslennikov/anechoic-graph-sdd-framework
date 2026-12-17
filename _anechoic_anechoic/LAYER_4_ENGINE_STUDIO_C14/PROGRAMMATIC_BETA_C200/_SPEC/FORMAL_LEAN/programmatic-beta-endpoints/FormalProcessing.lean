import EngineRuntime
import DbServer
import Intake
import ProjectModel
import ProjectDataCatalog

namespace Anechoic.Programmatic.Endpoint

structure ProjectSchemaCommit where
  scope : RuntimeScope
  database : DatabaseTarget
  openingInvocationId : String
  tablesCommit : String
  installed : List DataObject

def settleSchema (state : RuntimeState) (receipt : ProjectSchemaCommit) : Option RuntimeState := do
  let boot ← state.config
  let opened ← state.databaseOpening
  if state.stage == .databaseOpen && verifiesOpening boot.openingCall opened &&
      receipt.scope == boot.scope && receipt.database == boot.database &&
      receipt.openingInvocationId == opened.invocation.invocationId &&
      !receipt.tablesCommit.isEmpty && acceptsStageOneSchema receipt.installed then
    some { state with stage := .schemaReady }
  else none

inductive FormalKind where
  | model | structureIdentity | architecture
  deriving DecidableEq, Repr

def formalBuilderOrder : List FormalKind := [.model, .structureIdentity, .architecture]

structure FormalTrigger where
  project : String
  kind : FormalKind
  deriving DecidableEq, Repr

/-- Keep one pending trigger per Project and builder. An active build is outside this queue. -/
def enqueueFormalTrigger (trigger : FormalTrigger) (pending : List FormalTrigger) :
    List FormalTrigger :=
  if pending.contains trigger then pending else pending ++ [trigger]

/-- Current and Last handled share the section key and row shape within a Project. -/
structure FormalSectionRow extends HashRow where
  atomVersion : Nat
  deriving DecidableEq, Repr

def sectionBuilder (manifest : ManifestKind) (part : Section) : Option FormalKind :=
  match defaultSectionOwner manifest part with
  | some .projectModel => some .model
  | some .projectStructure => some .structureIdentity
  | some .architecture => some .architecture
  | _ => none

/-- Compare matched section rows. An absent Current row represents a confirmed removal. -/
def sectionTrigger (project : String) (manifest : ManifestKind) (key : SectionKey)
    (current lastHandled : Option FormalSectionRow) : Option FormalTrigger :=
  if current.all (·.key == key) && lastHandled.all (·.key == key) &&
      current.map (·.hash) != lastHandled.map (·.hash) then
    (sectionBuilder manifest key.part).map (FormalTrigger.mk project)
  else none

-- Builders read their full manifest set and record Last handled on successful commit.
def queue_formal_update (state : RuntimeState) (scope : RuntimeScope) (kind : ManifestKind) (key : SectionKey)
    (current last_handled : Option FormalSectionRow) (pending : List FormalTrigger) :
    List FormalTrigger :=
  if state.foregroundReadyFor scope then
    match sectionTrigger scope.project kind key current last_handled with
    | some signal => enqueueFormalTrigger signal pending
    | none => pending
  else pending

def triggerFields : List (String × Shape) :=
  [runtimeScopeField, ("kind", .enum ["model", "structure", "architecture"])]

def triggeredProcessor (spec : Contract) : Contract :=
  { spec with input := { required := [runtimeScopeField] } }

def processorContract (spec : Contract) : Contract :=
  match spec.owner, spec.name with
  | .processors, "prepare_schema" =>
    { spec with
      input := { required := dbTargetFields ++ [("schema_version", .text), ("migration_basis", digest)] }
      output := schemaReceipt }
  | .engineRuntime, "find_pending_formal_work" =>
    { spec with
      input := { required := [runtimeScopeField] }
      output := .record [("pending", .array (.record triggerFields []))] [] }
  | .engineRuntime, "dispatch_processor" =>
    { spec with input := { required := triggerFields }, output := .record triggerFields [] }
  | .projectModel, "compileModelAndTemplates" => build_model
  | .projectStructure, "compileStructure"
  | .architecture, "publishToBeGraph" => triggeredProcessor spec
  | _, _ => spec

/-- A builder owns its last started input key when startup can rediscover old work. -/
def shouldStartBuild (trigger : InvocationTrigger) (inputChanged : Bool) (inputKey : String)
    (lastStarted : Except String (Option String)) : Except String Bool :=
  if inputKey.isEmpty then .error "Missing input identity"
  else if trigger == .explicit then .ok true
  else if !inputChanged then .ok false
  else lastStarted.map (fun prior => prior != some inputKey)

end Anechoic.Programmatic.Endpoint
