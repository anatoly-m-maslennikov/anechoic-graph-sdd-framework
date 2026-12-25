import RuntimeChecks

namespace Anechoic.Programmatic

/-- The serving owner serializes updates to this Project-keyed registry. -/
structure ServingRegistry where
  scopes : List RuntimeScope := []
  deriving DecidableEq, Repr

def ownsServingProject (registry : ServingRegistry) (scope : RuntimeScope) : Bool :=
  registry.scopes.filter (fun active => active.project == scope.project) == [scope]

def claimServingProject (registry : ServingRegistry) (scope : RuntimeScope) : Option ServingRegistry :=
  if [scope.project, scope.runtime, scope.instanceId].any String.isEmpty then none
  else if ownsServingProject registry scope then some registry
  else if registry.scopes.any (fun active => active.project == scope.project) then none
  else some ⟨scope :: registry.scopes⟩

/-- Settlement is the owner observation after the scoped Runtime and watcher stop. -/
def releaseServingProject (registry : ServingRegistry) (scope : RuntimeScope)
    (settled : RuntimeScope) (terminal : RuntimeState) : Option ServingRegistry :=
  if scope == settled && terminal.stage == .terminated && terminal.stoppedScope == some scope &&
      ownsServingProject registry scope then
    some ⟨registry.scopes.filter (· != scope)⟩
  else none

def startOwnedWatcher (registry : ServingRegistry) (installed : InstalledFramework)
    (admitted : BootInput) (state : RuntimeState) (identity : String) : Option RuntimeState :=
  if ownsServingProject registry admitted.scope && state.config.map BootInput.scope == some admitted.scope then
    step installed admitted state (.startAnechoic identity)
  else none

example : (claimServingProject {} runtimeScope).bind (fun registry =>
    claimServingProject registry { runtimeScope with instanceId := "other-instance" }) = none := by decide

example : let successor := { runtimeScope with instanceId := "successor" }
    releaseServingProject ⟨[successor]⟩ runtimeScope runtimeScope { stage := .terminated } = none := by decide

example : releaseServingProject ⟨[runtimeScope]⟩ runtimeScope runtimeScope {} = none := by decide

example :
    let registry : ServingRegistry := ⟨[runtimeScope]⟩
    let stopped := fun scope => step shipped startupInput
      { stage := .anechoicRunning, config := some { startupInput with scope := scope } } (.stopProject scope)
    (stopped runtimeScope).bind (releaseServingProject registry runtimeScope runtimeScope) = some {} ∧
    (stopped { runtimeScope with instanceId := "other" }).bind
      (releaseServingProject registry runtimeScope runtimeScope) = none := by decide

example : let first : ServingRegistry := ⟨[runtimeScope]⟩
    let beforeWatcher := run shipped startupInput {} (startup.take 3)
    (beforeWatcher.bind (fun state => startOwnedWatcher first shipped startupInput state "watcher")).isSome = true ∧
    (beforeWatcher.bind (fun state => startOwnedWatcher {} shipped startupInput state "watcher")).isNone = true := by decide

end Anechoic.Programmatic
