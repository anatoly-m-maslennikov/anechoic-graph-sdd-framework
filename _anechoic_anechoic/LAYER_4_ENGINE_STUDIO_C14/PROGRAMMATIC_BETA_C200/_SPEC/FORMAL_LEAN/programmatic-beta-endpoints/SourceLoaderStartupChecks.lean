open Anechoic.Programmatic

private def startup_inputs : RuntimeProjectAdmission.StartupInputs :=
  ⟨⟨["/project"]⟩, startupInput.settings, shipped, [⟨"/project", startupInput, ".anechoic", "AN"⟩]⟩

private def admission : Option RuntimeProjectAdmission.ProjectAdmission :=
  (RuntimeProjectAdmission.admit_enabled_project startup_inputs {} "trace"
    ⟨"/project", startupInput.manifest⟩).toOption

private def watching : RuntimeState :=
  { config := some startupInput, stage := .anechoicRunning,
    watcher := some ⟨runtimeScope, "shared", startupInput.anechoicRoots, []⟩ }

#guard admission.any fun selected =>
  let request := selected.project.loader_request
  let start : StartAnechoicLoader := fun _ subscription =>
    RuntimeWatcher.subscribe_admitted_watcher selected.registry watching
      (.component (displayName .anechoicLoader)) "trace" subscription
  (start_loaders selected watching "trace" start request).isOk &&
    !(start_loaders selected watching "trace" start { request with project_prefix := "XX" }).isOk &&
    !(start_loaders selected watching "trace"
      (fun _ subscription => .ok ⟨subscription.scope, "foreign", subscription.roots⟩) request).isOk

#guard admission.any fun selected =>
  let stop : StopAnechoicLoader := fun scope =>
    if scope == runtimeScope then .ok () else .error (.invalid_input "Foreign stop scope")
  (stop_loaders selected watching stop ⟨"/project"⟩).isOk &&
    !(stop_loaders selected watching stop ⟨"/foreign"⟩).isOk &&
    !(stop_loaders selected watching (fun _ => .error (.invalid_input "Stop refused")) ⟨"/project"⟩).isOk
