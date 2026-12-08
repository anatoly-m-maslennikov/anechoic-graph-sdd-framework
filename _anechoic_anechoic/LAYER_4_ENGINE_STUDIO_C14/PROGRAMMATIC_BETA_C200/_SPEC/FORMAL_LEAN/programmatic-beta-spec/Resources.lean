import Runtime

namespace Anechoic.Programmatic

structure ResourceObservation where
  runtimeScope : RuntimeScope
  scope : String
  ramBytes : Nat
  diskBytes : Nat
  cpuMilliCores : Nat
  deriving DecidableEq, Repr

def withinEnvelope (envelope : ResourceEnvelope) (observed : ResourceObservation) : Bool :=
  validEnvelope envelope && observed.scope == envelope.scope && observed.ramBytes <= envelope.ramBytes &&
  observed.diskBytes <= envelope.diskBytes && observed.cpuMilliCores <= envelope.cpuMilliCores

inductive ResourceSettingsSource where
  | globalRuntimeSettings | projectManifest
  deriving DecidableEq, Repr

structure ResourceSettingsRead where
  source : ResourceSettingsSource
  runtimeScope : RuntimeScope
  settingsPin : String
  envelopes : List ResourceEnvelope
  deriving DecidableEq, Repr

/-- The read is attributed to the Runtime's admitted settings snapshot. -/
def runtimeResourceEnvelope (runtime : RuntimeState) (settings : ResourceSettingsRead)
    (accountingScope : String) : Option ResourceEnvelope := do
  let boot ← runtime.config
  if settings.source != .globalRuntimeSettings || settings.runtimeScope != boot.scope ||
      settings.settingsPin.isEmpty || settings.settingsPin != boot.settings ||
      settings.envelopes != boot.resourceEnvelopes then none
  else match boot.resourceEnvelopes.filter (fun envelope => envelope.scope == accountingScope) with
    | [envelope] => if validEnvelope envelope then some envelope else none
    | _ => none

def admitsResourceObservation (runtime : RuntimeState) (settings : ResourceSettingsRead)
    (observed : ResourceObservation) : Bool :=
  observed.runtimeScope == settings.runtimeScope &&
    (runtimeResourceEnvelope runtime settings observed.scope).any (fun envelope => withinEnvelope envelope observed)

def resourceFixture : ResourceEnvelope := ⟨"engine", [.engineRuntime, .apiBackend], 500, 1000, 800⟩

example : withinEnvelope resourceFixture ⟨⟨"project", "runtime", "instance"⟩, "engine", 500, 1000, 800⟩ =
    true := by decide
example : withinEnvelope resourceFixture ⟨⟨"project", "runtime", "instance"⟩, "foreign", 500, 1000, 800⟩ =
    false := by decide
example : withinEnvelope resourceFixture ⟨⟨"project", "runtime", "instance"⟩, "engine", 500, 1001, 800⟩ =
    false := by decide

end Anechoic.Programmatic
