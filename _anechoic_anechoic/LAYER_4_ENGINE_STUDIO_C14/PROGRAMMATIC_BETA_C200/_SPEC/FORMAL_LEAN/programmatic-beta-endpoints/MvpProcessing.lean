import EngineRuntime
import DbServer
import Intake
import ProjectModel

namespace Anechoic.Programmatic.Endpoint

inductive MvpFormalKind where
  | model | structureIdentity | architecture
  deriving DecidableEq, Repr

structure MvpFormalTrigger where
  project : String
  kind : MvpFormalKind
  deriving DecidableEq, Repr

/-- Keep one pending trigger per Project and builder. An active build is outside this queue. -/
def enqueueMvpFormalTrigger (trigger : MvpFormalTrigger) (pending : List MvpFormalTrigger) :
    List MvpFormalTrigger :=
  if pending.contains trigger then pending else pending ++ [trigger]

/-- Current and Last handled share the section key and row shape within a Project. -/
structure MvpFormalSectionRow extends HashRow where
  atomVersion : Nat
  deriving DecidableEq, Repr

def mvpSectionBuilder (manifest : ManifestKind) (part : Section) : Option MvpFormalKind :=
  match defaultSectionOwner manifest part with
  | some .projectModel => some .model
  | some .projectStructure => some .structureIdentity
  | some .architecture => some .architecture
  | _ => none

/-- Compare matched section rows. An absent Current row represents a confirmed removal. -/
def mvpSectionTrigger (project : String) (manifest : ManifestKind) (key : SectionKey)
    (current lastHandled : Option MvpFormalSectionRow) : Option MvpFormalTrigger :=
  if current.all (·.key == key) && lastHandled.all (·.key == key) &&
      current.map (·.hash) != lastHandled.map (·.hash) then
    (mvpSectionBuilder manifest key.part).map (MvpFormalTrigger.mk project)
  else none

-- Builders read their full manifest set and record Last handled on successful commit.
def queue_formal_update (project : String) (kind : ManifestKind) (key : SectionKey)
    (current last_handled : Option MvpFormalSectionRow) (pending : List MvpFormalTrigger) :
    List MvpFormalTrigger :=
  match mvpSectionTrigger project kind key current last_handled with
  | some signal => enqueueMvpFormalTrigger signal pending
  | none => pending

def mvpTriggerFields : List (String × Shape) :=
  [runtimeScopeField, ("kind", .enum ["model", "structure", "architecture"])]

def mvpTriggeredProcessor (spec : Contract) : Contract :=
  { spec with
    input := { required := [runtimeScopeField] }
    output := .record [("settlement", .literal "committed")] [] }

def mvpProcessorContract (spec : Contract) : Contract :=
  match spec.owner, spec.name with
  | .processors, "prepare_schema" =>
    { spec with
      input := { required := dbTargetFields ++ [("schema_version", .text), ("migration_basis", digest)] }
      output := .record [("settlement", .literal "committed")] [] }
  | .processors, "materialize_current_hashes" =>
    let basis := [runtimeScopeField, ("anechoic_generation", digest)]
    { spec with
      input := { required := basis }
      output := .record (basis ++ [("current_hashes", boundTable),
        ("count", .u64), ("settlement", .literal "committed")]) [] }
  | .engineRuntime, "find_pending_formal_work" =>
    { spec with
      input := { required := [runtimeScopeField] }
      output := .record [("pending", .array (.record mvpTriggerFields []))] [] }
  | .engineRuntime, "dispatch_processor" =>
    { spec with input := { required := mvpTriggerFields }, output := .record mvpTriggerFields [] }
  | .projectModel, "compileModelAndTemplates" =>
    let builder := mvpTriggeredProcessor spec
    { builder with output := modelSettlements builder.output }
  | .projectStructure, "compileStructure"
  | .architecture, "publishToBeGraph" => mvpTriggeredProcessor spec
  | _, _ => spec

/-- A builder owns its last started input key when startup can rediscover old work. -/
def shouldStartMvpBuild (trigger : InvocationTrigger) (inputChanged : Bool) (inputKey : String)
    (lastStarted : Except String (Option String)) : Except String Bool :=
  if inputKey.isEmpty then .error "Missing input identity"
  else if trigger == .explicit then .ok true
  else if !inputChanged then .ok false
  else lastStarted.map (fun prior => prior != some inputKey)

end Anechoic.Programmatic.Endpoint
