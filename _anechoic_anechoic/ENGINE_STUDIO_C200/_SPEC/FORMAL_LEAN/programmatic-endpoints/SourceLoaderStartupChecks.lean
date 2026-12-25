open Anechoic.Programmatic

private def startup_inputs : RuntimeProjectAdmission.StartupInputs :=
  ⟨⟨["/project"]⟩, startupInput.settings, shipped, [⟨"/project", startupInput, ".anechoic", "AN", "/project/atoms.duckdb"⟩]⟩

private def admission : Option RuntimeProjectAdmission.ProjectAdmission :=
  (RuntimeProjectAdmission.admit_enabled_project startup_inputs {} "trace"
    ⟨"/project", startupInput.manifest⟩).toOption

private def watching : RuntimeState :=
  { config := some startupInput, stage := .anechoicRunning,
    watcher := some ⟨runtimeScope, "shared", startupInput.anechoicRoots, []⟩,
    startupWriter := ForegroundPipelineFixtures.fixture_runtime.startupWriter }

#guard admission.any fun selected =>
  let request := selected.project.loader_request
  let start : StartAnechoicLoader := fun foreground =>
    match RuntimeWatcher.subscribe_admitted_watcher selected.registry watching
      (.component (displayName .anechoicLoader)) "trace" ⟨foreground.batch.scope, foreground.batch.coveredPaths⟩ with
    | .error _ => .failure (.invalid_input "Fixture watcher attachment failed")
    | .ok subscription =>
      let database := { ForegroundPipelineFixtures.fixture_staging_database with scope := subscription.scope }
      let ports := { ForegroundPipelineFixtures.fixture_ports with
        capture := fun batch => .ok ⟨[], some batch.coveredPaths⟩ }
      _root_.load_anechoic database
        ⟨subscription.scope, subscription.watcher_id, subscription.roots, []⟩ ports "trace" foreground
  let batch := { ForegroundPipelineFixtures.fixture_load.batch with
    scope := runtimeScope, watcher := "shared", coveredPaths := startupInput.anechoicRoots, observedEffects := [] }
  let foreground : LoadRequest := ⟨"start/foreground", batch⟩
  let assigned := { ForegroundPipelineFixtures.fixture_issues with scope := runtimeScope }
  (start_project_loaders selected watching batch assigned
    (_root_.start_loaders selected watching "trace" foreground start) "trace").isOk &&
    !(_root_.start_loaders selected watching "trace" foreground start { request with project_prefix := "XX" }).isOk &&
    !(_root_.start_loaders selected watching "trace" foreground
      (fun _ => ForegroundPipelineFixtures.first_load) request).isOk

#guard admission.any fun selected =>
  let stop : StopAnechoicLoader := fun scope =>
    if scope == runtimeScope then .ok () else .error (.invalid_input "Foreign stop scope")
  (_root_.stop_loaders selected watching stop ⟨"/project"⟩).isOk &&
    !(_root_.stop_loaders selected watching stop ⟨"/foreign"⟩).isOk &&
    !(_root_.stop_loaders selected watching (fun _ => .error (.invalid_input "Stop refused")) ⟨"/project"⟩).isOk

example (binding : FormalSpec.Api.IpcBinding) :
    (Contract.start_loaders binding).input.parameters = RuntimeEndpoint.StartLoadersRequest ∧
    (Contract.start_loaders binding).output = RuntimeEndpoint.Reply StagingCommit ∧
    (Contract.stop_loaders binding).input.parameters = RuntimeEndpoint.StopLoadersRequest ∧
    (Contract.stop_loaders binding).output = RuntimeEndpoint.Reply Unit := ⟨rfl, rfl, rfl, rfl⟩

run_cmd do
  FormalSpec.check_section_definitions "Formal Access"
    "open FormalSpec.Api\ndef access : Api.Access := {}" ["access"]
  FormalSpec.check_section_definitions "Formal Contract"
    "open FormalSpec.Api\ndef start_loaders := ()\ndef stop_loaders := ()" ["start_loaders", "stop_loaders"]

/-- error: Formal Access must define exactly [access] -/
#guard_msgs in
run_cmd do
  FormalSpec.check_section_definitions "Formal Access"
    "open FormalSpec.Api\ndef access := ()\ndef extra := ()" ["access"]

/-- error: Formal Contract must define exactly [start_loaders, stop_loaders] -/
#guard_msgs in
run_cmd do
  FormalSpec.check_section_definitions "Formal Contract"
    "open FormalSpec.Api\ndef start_loaders := ()" ["start_loaders", "stop_loaders"]

/-- error: Formal Access must contain only definitions -/
#guard_msgs in
run_cmd do
  FormalSpec.check_section_definitions "Formal Access"
    "set_option autoImplicit true\ndef access := ()" ["access"]
