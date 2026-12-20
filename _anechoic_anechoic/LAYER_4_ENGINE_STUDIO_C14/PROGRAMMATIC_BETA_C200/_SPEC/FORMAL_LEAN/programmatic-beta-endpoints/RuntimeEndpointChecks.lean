open Anechoic.Programmatic
open Anechoic.Programmatic.RuntimeProjectAdmission (ConfiguredProject StartupInputs)
open Anechoic.Programmatic.RuntimeStop (OwnerObservation)

private def admission_inputs : StartupInputs :=
  ⟨⟨["/project"]⟩, startupInput.settings, shipped, [⟨"/project", startupInput, ".anechoic", "AN", "/project/atoms.duckdb"⟩]⟩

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

private def with_live_admission (check : RuntimeProjectAdmission.ProjectAdmission → Bool) : Bool :=
  (_root_.admit_project admission_inputs {} "trace" ⟨"/project", startupInput.manifest⟩).toOption.any check

#guard with_live_admission fun admission =>
  let stop_loaders := fun request : RuntimeEndpoint.StopLoadersRequest =>
    if request.project_folder == "/project" then .ok () else .error (.invalid_input "Wrong folder")
  match _root_.stop_project admission live_registry live_runtime stop_loaders
    (fun scope => .stopped scope (some "watcher") settled_runtime) "trace" runtimeScope with
  | .ok stopped => stopped.scope == runtimeScope && stopped.registry.scopes.isEmpty
  | _ => false

#guard with_live_admission fun admission =>
  let config := live_runtime.config.map fun boot => { boot with manifest := "reloaded-manifest" }
  let reloaded := { live_runtime with config := config }
  match _root_.stop_project admission live_registry reloaded (fun _ => .ok ())
    (fun scope => .stopped scope (some "watcher") settled_runtime) "trace" runtimeScope with
  | .ok stopped => stopped.registry.scopes.isEmpty
  | _ => false

#guard with_live_admission fun admission =>
  match _root_.stop_project admission live_registry live_runtime (fun _ => .ok ())
    (fun scope => .stopped scope (some "other-watcher") settled_runtime) "trace" runtimeScope with
  | .error (.internal_error (.stop_outcome_unknown scope) "trace") => scope == runtimeScope
  | _ => false

#guard with_live_admission fun admission =>
  match _root_.stop_project admission live_registry live_runtime
    (fun _ => .error (.internal_error .stop_refused "loader-trace"))
    (fun scope => .stopped scope (some "watcher") settled_runtime) "trace" runtimeScope with
  | .error (.internal_error .stop_refused "loader-trace") => true
  | _ => false

#guard with_live_admission fun admission =>
  match _root_.stop_project admission live_registry live_runtime (fun _ => .ok ())
    (fun _ => .unknown) "trace" { runtimeScope with instanceId := "foreign" } with
  | .error (.invalid_input _) => true
  | _ => false

#guard match _root_.attach_shared_watcher live_registry live_runtime (.component (displayName .apiBackend))
    "trace" ⟨runtimeScope, ["atoms"]⟩ with
  | .error (.invalid_input _) => true
  | _ => false

#guard
  let alias := { admission_inputs with
    settings := ⟨["/project", "/alternate"]⟩
    projects := admission_inputs.projects ++ [⟨"/alternate", startupInput, ".anechoic", "AN", "/project/atoms.duckdb"⟩] }
  match _root_.admit_project alias {} "trace" ⟨"/project", startupInput.manifest⟩ with
  | .error (.internal_error .invalid_settings_basis "trace") => true
  | _ => false
