import Resources
import RuntimeChecks

namespace Anechoic.Programmatic

def resourceSettingsFixture : ResourceSettingsRead :=
  ⟨.globalRuntimeSettings, runtimeScope, startupInput.settings, [resourceFixture]⟩

def resourceRuntime : Option RuntimeState := run shipped startupInput {} bootstrapReady

def resourceAfterReload : Option RuntimeState :=
  run shipped startupInput {} (bootstrapReady ++ [.activateManifest manifestCommit])

def resourcesAfterRestart : Option RuntimeState :=
  let admitted := { startupInput with
    settings := "settings-2"
    resourceEnvelopes := [{ resourceFixture with ramBytes := 400 }] }
  step shipped admitted {} (.loadBootstrap admitted)

example : resourceRuntime.any (fun runtime =>
    admitsResourceObservation runtime resourceSettingsFixture ⟨runtimeScope, "engine", 500, 1000, 800⟩ &&
    !admitsResourceObservation runtime { resourceSettingsFixture with source := .projectManifest }
      ⟨runtimeScope, "engine", 500, 1000, 800⟩) = true := by decide

example : resourceAfterReload.any (fun runtime =>
    runtime.config.any (fun boot => boot.manifest == "manifest-2" && boot.settings == "settings-1") &&
    admitsResourceObservation runtime resourceSettingsFixture ⟨runtimeScope, "engine", 500, 1000, 800⟩ &&
    !admitsResourceObservation runtime { resourceSettingsFixture with settingsPin := "settings-2" }
      ⟨runtimeScope, "engine", 500, 1000, 800⟩) = true := by decide

example : resourcesAfterRestart.any (fun runtime =>
    let newSettings := { resourceSettingsFixture with
      settingsPin := "settings-2"
      envelopes := [{ resourceFixture with ramBytes := 400 }] }
    !admitsResourceObservation runtime resourceSettingsFixture ⟨runtimeScope, "engine", 400, 1000, 800⟩ &&
    admitsResourceObservation runtime newSettings ⟨runtimeScope, "engine", 400, 1000, 800⟩ &&
    !admitsResourceObservation runtime newSettings ⟨runtimeScope, "engine", 401, 1000, 800⟩) = true := by decide

example : resourceRuntime.any (fun runtime =>
    !admitsResourceObservation runtime { resourceSettingsFixture with envelopes := [resourceFixture, resourceFixture] }
      ⟨runtimeScope, "engine", 500, 1000, 800⟩ &&
    !admitsResourceObservation runtime { resourceSettingsFixture with runtimeScope :=
      { runtimeScope with instanceId := "different-instance" } } ⟨runtimeScope, "engine", 500, 1000, 800⟩ &&
    !admitsResourceObservation runtime { resourceSettingsFixture with envelopes :=
      [{ resourceFixture with ramBytes := 501 }] } ⟨runtimeScope, "engine", 501, 1000, 800⟩ &&
    !admitsResourceObservation runtime resourceSettingsFixture ⟨runtimeScope, "other-accounting-scope", 1, 1, 1⟩ &&
    !admitsResourceObservation runtime resourceSettingsFixture
      ⟨{ runtimeScope with instanceId := "different-instance" }, "engine", 500, 1000, 800⟩) = true := by decide

example : let replaced := { startupInput with resourceEnvelopes := [{ resourceFixture with diskBytes := 2000 }] };
  let duplicate := { startupInput with resourceEnvelopes := [resourceFixture, resourceFixture] };
  step shipped startupInput {} (.loadBootstrap replaced) = none ∧
  step shipped duplicate {} (.loadBootstrap duplicate) = none := by decide

example :
    let overlap := { startupInput with
      resourceEnvelopes := [resourceFixture, { resourceFixture with scope := "another-domain" }] }
    let distinct := { startupInput with
      resourceEnvelopes := [resourceFixture,
        { resourceFixture with scope := "storage-domain", members := [.dbServer] }] }
    step shipped overlap {} (.loadBootstrap overlap) = none ∧
    (step shipped distinct {} (.loadBootstrap distinct)).isSome := by decide

end Anechoic.Programmatic
