open Anechoic.Programmatic
open Anechoic.Programmatic.RuntimeProjectAdmission (ProjectAdmission StartupInputs)

private def inputs : StartupInputs :=
  ⟨⟨["/project"]⟩, startupInput.settings, shipped, [⟨"/project", startupInput, ".anechoic", "AN", "/project/atoms.duckdb"⟩]⟩

private def selected : Option ProjectAdmission :=
  (_root_.admit_project inputs {} "trace" ⟨"/project", startupInput.manifest⟩).toOption

private def start_request : RuntimeStart.Request :=
  ⟨runtimeScope, "/project", startupInput.frameworkVersion, startupInput.manifest,
    startupInput.settings, startupInput.shippedModel, startupInput.database⟩

#guard selected.any fun admission =>
  match _root_.start_project shipped admission admission.registry {} "trace" start_request with
  | .ok ⟨state, .starting⟩ => state.stage == .modelLoaded && !state.apiReady && state.config == some startupInput
  | _ => false

#guard selected.any fun admission =>
  let state := (run shipped startupInput {} bootstrapReady).getD {}
  match _root_.start_project shipped admission admission.registry state "trace" start_request with
  | .ok ⟨readback, .ready receipt⟩ => readback == state && receipt == foregroundCommit
  | _ => false

#guard selected.any fun admission =>
  let retired : RuntimeState := { stage := .terminated, stoppedScope := some runtimeScope }
  match _root_.start_project shipped admission admission.registry retired "trace" start_request with
  | .error (.invalid_input _) => true
  | _ => false

#guard selected.any fun admission =>
  match _root_.start_project shipped admission {} {} "trace" start_request with
  | .error (.invalid_input _) => true
  | _ => false

#guard selected.any fun admission =>
  let foreign := { start_request with database := { startupInput.database with storageId := "foreign-storage" } }
  match _root_.start_project shipped admission admission.registry {} "trace" foreign with
  | .error (.invalid_input _) => true
  | _ => false
