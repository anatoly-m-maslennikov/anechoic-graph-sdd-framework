import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

structure ComponentContract where
  component : Component
  manifest : ComponentManifest
  direct : List Contract
  delegated : List Component

def componentContract (component : Component) : ComponentContract :=
  ⟨component, manifest component, endpoints component, children component⟩

def coveredWork : List Work := [
  .admitProject, .superviseRuntime, .sharedWatcher, .ownQueues, .hotReloadManifest,
  .createDatabase, .openDatabase, .executeSql, .dbServerHealth, .manageSourceLoaders, .stageAnechoic, .stageImplementation,
  .setupSchema, .manageRetention, .publishProjectManifest, .hashFormalSections,
  .compileModelAndTemplates, .compileStructure, .publishToBeGraph, .publishAsIsGraph,
  .checkSpecBindings, .publishAtomsAndRelations, .publishAudits, .atomLifecycle,
  .componentLifecycle, .specBindLifecycle, .serveToolCatalog, .discoverToolMetadata,
  .dispatchHttp, .exportOpenApi, .workspace, .queryRun, .queryPage, .queryCheck, .savedViews,
  .explicitRebuild, .retainedResults, .serveMcp, .renderConsole, .adaptDatabase, .adaptFiles]

def coversDeclaredWork : Bool :=
  coveredWork.all (fun work => (endpoints (owner work)).any (fun endpoint => endpoint.work == work))

def checkedComponent (contract : ComponentContract) : Bool :=
  let key := contract.component
  contract.manifest.identity == identity key && contract.delegated == children key &&
  contract.manifest.contract.api == contractKind key &&
  coveredWork.all (fun work => contract.manifest.contract.access work == permitsWork key work) &&
  contract.direct == endpoints key &&
  contract.direct.all (fun entry => entry.owner == key && validContract entry) &&
  (!contract.direct.isEmpty || !contract.delegated.isEmpty) &&
  (key == .workbench || contract.direct.length <= 15)

def allComponentContracts : List ComponentContract := components.map componentContract

#guard allComponentContracts.all checkedComponent
example : coversDeclaredWork = true := by decide

example : acceptsReply apply_file_effects
    (.partiallySucceeded none ⟨.outcomeUnknown, "unknown", "Later edit unavailable"⟩) = false := by decide

example : validDelegation { mcp_call_tool with cases := [success [.file]] } = false ∧
    validDelegation { submit_workspace_action with cases := [success [.database]] } = false ∧
    validDelegation { invoke_tool with cases := [success [.file]] } = false := by decide

example :
    let root := componentContract .dbServer
    checkedComponent { root with manifest := { root.manifest with contract.access := fun _ => true } } = false ∧
    checkedComponent { root with manifest := { root.manifest with contract.api := .delegation } } = false ∧
    checkedComponent { root with direct := root.direct.drop 1 } = false := by decide

theorem allWorkListed (work : Work) : work ∈ coveredWork := by cases work <;> decide

end Anechoic.Programmatic.Endpoint
