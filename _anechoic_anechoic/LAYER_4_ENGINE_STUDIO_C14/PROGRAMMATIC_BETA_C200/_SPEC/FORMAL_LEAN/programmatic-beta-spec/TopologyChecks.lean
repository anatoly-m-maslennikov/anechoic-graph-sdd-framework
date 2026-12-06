import Manifest

namespace Anechoic.Programmatic

def expectedRoots : List Component :=
  [.engineRuntime, .dbServer, .sourceLoaders, .processors, .tools, .apiBackend, .mcp, .iweConsole]

def expectedShared : List Component := [.dbAdapter, .fileAdapter]

def expectedChildren : List (Component × Component) := [
  (.sourceLoaders, .anechoicLoader), (.sourceLoaders, .implementationLoader),
  (.processors, .projectModel), (.processors, .projectStructure), (.processors, .architecture),
  (.processors, .implementationAnalysis), (.processors, .atomProjection),
  (.tools, .atomLifecycle), (.tools, .componentLifecycle), (.tools, .specBindLifecycle),
  (.apiBackend, .workbench)]

def exactHierarchy : Bool :=
  roots == expectedRoots && sharedLibraries == expectedShared &&
  roots.flatMap (fun root => (children root).map (fun child => (root, child))) == expectedChildren &&
  topologyAgrees

example : exactHierarchy = true := by decide

theorem everyComponentListed (component : Component) : component ∈ components := by
  cases component <;> decide

theorem dbServerWork (work : Work) : permitsWork .dbServer work = true ↔
    work = .createDatabase ∨ work = .openDatabase ∨ work = .executeSql ∨ work = .dbServerHealth := by
  cases work <;> decide

theorem uniqueWorkOwner (left right : Component) (work : Work)
    (hLeft : permitsWork left work = true) (hRight : permitsWork right work = true) : left = right := by
  simp only [permitsWork, beq_iff_eq] at hLeft hRight
  exact hLeft.symm.trans hRight

example : displayName .iweConsole = "IWE Console" ∧
    displayName .workbench = "IWE Console Services" ∧
    parent .workbench = some .apiBackend := by decide

example :
    (components.filter (fun component => (manifest component).solution.process_lifetime == some .long_lived)) =
      [.engineRuntime, .dbServer, .apiBackend, .mcp] ∧
    process_lifetime .watcher = some .long_lived ∧
    (components.filter (fun component => (manifest component).solution.process_lifetime == some .short_lived)) =
      [.anechoicLoader, .implementationLoader, .projectModel, .projectStructure, .architecture,
        .implementationAnalysis, .atomProjection, .atomLifecycle, .componentLifecycle, .specBindLifecycle] ∧
    (manifest .anechoicLoader).solution.lifetime = .continuousAfterStart := by decide

end Anechoic.Programmatic
