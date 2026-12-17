open Anechoic.Programmatic
open Anechoic.Programmatic.RuntimeProjectAdmission (ConfiguredProject StartupInputs)
open Anechoic.Programmatic.RuntimeStop (OwnerObservation)

private def admission_inputs : StartupInputs :=
  ⟨⟨["/project"]⟩, startupInput.settings, shipped, [⟨"/project", startupInput⟩]⟩

private def live_registry : ServingRegistry := ⟨[runtimeScope]⟩

private def live_runtime : RuntimeState :=
  (run shipped startupInput {} bootstrapReady).getD {}

private def settled_runtime : RuntimeState :=
  { stage := .terminated, stoppedScope := some runtimeScope }

#guard match _root_.admit_project admission_inputs {} "trace" ⟨"/project", startupInput.manifest⟩ with
  | .ok admitted => ownsServingProject admitted.registry runtimeScope
  | .error _ => false

#guard match _root_.admit_project admission_inputs {} "trace" ⟨"/project", "stale-manifest"⟩ with
  | .error (.invalid_input _) => true
  | _ => false

#guard
  let duplicate := { admission_inputs with projects := admission_inputs.projects ++ admission_inputs.projects }
  match _root_.admit_project duplicate {} "trace" ⟨"/project", startupInput.manifest⟩ with
  | .error (.internal_error .invalid_settings_basis "trace") => true
  | _ => false

#guard
  let other := { runtimeScope with instanceId := "other-instance" }
  match _root_.admit_project admission_inputs ⟨[other]⟩ "trace" ⟨"/project", startupInput.manifest⟩ with
  | .error (.internal_error (.conflicting_project_binding _) "trace") => true
  | _ => false

#guard match _root_.attach_shared_watcher live_registry live_runtime (.component (displayName .anechoicLoader)) "trace" ⟨runtimeScope, ["atoms"]⟩ with
  | .ok subscribed => subscribed == ⟨runtimeScope, "watcher", ["atoms"]⟩
  | _ => false

#guard match _root_.attach_shared_watcher live_registry live_runtime (.component (displayName .anechoicLoader)) "trace" ⟨runtimeScope, ["src"]⟩ with
  | .error (.invalid_input _) => true
  | _ => false

#guard match _root_.attach_shared_watcher live_registry
    { live_runtime with watcher := none } (.component (displayName .anechoicLoader)) "trace" ⟨runtimeScope, ["atoms"]⟩ with
  | .error (.internal_error .watcher_unavailable "trace") => true
  | _ => false

#guard match _root_.stop_project live_registry live_runtime
    (fun scope => .stopped scope (some "watcher") settled_runtime) "trace" runtimeScope with
  | .ok stopped => stopped.scope == runtimeScope && stopped.registry.scopes.isEmpty
  | _ => false

#guard match _root_.stop_project live_registry live_runtime
    (fun scope => .stopped scope (some "other-watcher") settled_runtime) "trace" runtimeScope with
  | .error (.internal_error (.stop_outcome_unknown scope) "trace") => scope == runtimeScope
  | _ => false

#guard match _root_.stop_project live_registry live_runtime (fun _ => .unknown) "trace"
    { runtimeScope with instanceId := "foreign" } with
  | .error (.invalid_input _) => true
  | _ => false

#guard match _root_.attach_shared_watcher live_registry live_runtime (.component (displayName .apiBackend))
    "trace" ⟨runtimeScope, ["atoms"]⟩ with
  | .error (.invalid_input _) => true
  | _ => false

#guard
  let alias := { admission_inputs with
    settings := ⟨["/project", "/alternate"]⟩
    projects := admission_inputs.projects ++ [⟨"/alternate", startupInput⟩] }
  match _root_.admit_project alias {} "trace" ⟨"/project", startupInput.manifest⟩ with
  | .error (.internal_error .invalid_settings_basis "trace") => true
  | _ => false
