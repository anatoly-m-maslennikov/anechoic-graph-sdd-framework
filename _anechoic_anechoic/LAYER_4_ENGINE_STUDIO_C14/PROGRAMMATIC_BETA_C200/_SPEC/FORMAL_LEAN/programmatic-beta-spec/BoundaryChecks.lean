import Manifest

namespace Anechoic.Programmatic

example : roots.length = 8 := by decide
example : sharedLibraries.length = 2 := by decide
example : components.length = 22 := by decide
example : components.Nodup := by decide
example : topologyAgrees = true := by decide
example : (manifest .workbench).identity.container = some .apiBackend := by decide
example : implementationLanguage .dbServer = some .rust := by decide
example : implementationLanguage .implementationAnalysis = some .python := by decide
example : (manifest .projectModel).contract.access .compileModelAndTemplates = true := by decide
example : (manifest .dbServer).contract.access .compileStructure = false := by decide
example : (manifest .architecture).contract.access .publishAsIsGraph = false := by decide
example : publicToolProvider .mcp = some .apiBackend := by decide
example : publicToolProvider .iweConsole = some .apiBackend := by decide

def loadScope : AccessScope := ⟨"project-a", "run-a", "instance-a", .anechoicLoader, "stg.atoms", "load"⟩

def loadGrant : Grant := ⟨loadScope, .dbAdapter, .dbWrite, .rw⟩

def loadRequest : AccessRequest := ⟨loadScope, .dbAdapter, .dbWrite⟩

example : admits loadGrant loadRequest = true := by decide
example : admits { loadGrant with mode := .ro } loadRequest = false := by decide
example : admits loadGrant { loadRequest with scope := { loadScope with runtime := "run-b" } } =
    false := by decide
example : admits loadGrant { loadRequest with through := .dbServer } = false := by decide

theorem toolsDoNotWriteDb (editTool : Component)
    (tool : editTool = .atomLifecycle ∨ editTool = .componentLifecycle ∨ editTool = .specBindLifecycle) :
    permitsCaller editTool .dbWrite = false := by
  rcases tool with exactTool | exactTool | exactTool <;> subst editTool <;> decide

example : permitsCaller .atomLifecycle .dbRead = true ∧
    permitsCaller .componentLifecycle .dbRead = false ∧
    permitsCaller .specBindLifecycle .dbRead = false := by decide

theorem discoveryIsReadOnly (effect : DiscoveryEffect) :
    permitsDiscovery effect = true ↔ effect = .readAdmittedProject ∨ effect = .readToolDescriptor := by
  cases effect <;> decide

end Anechoic.Programmatic
