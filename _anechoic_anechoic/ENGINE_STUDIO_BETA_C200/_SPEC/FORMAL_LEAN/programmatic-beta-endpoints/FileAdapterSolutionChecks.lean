private def fixture_project : ProjectOpen := ⟨⟨"project", "runtime", "instance"⟩, "/project"⟩

private def fixture_handle : FileHandle :=
  ⟨"file-handle", "project", "runtime", "instance", .atomLifecycle, "/project", .rw⟩

private def fixture_path (path : String) : PathBinding := ⟨"/project", path, "file-scope"⟩

private def fixture_context : FileContext where
  caller := .atomLifecycle
  project := some fixture_project
  startup_paths := []
  authorize := fun path action =>
    let scope : AccessScope := ⟨"project", "runtime", "instance", .atomLifecycle, path.scope, "edit-atom"⟩
    some (⟨scope, .fileAdapter, action, .rw⟩, ⟨scope, .fileAdapter, action⟩)

private def fixture_read : ReadPorts where
  open_project := fun _ mode => .ok { fixture_handle with mode }
  lookup := fun id => if id == fixture_handle.id then some fixture_handle else none
  resolve := some
  read := fun path => .ok ⟨path, ByteArray.empty, "bytes"⟩
  find := fun path => .ok ⟨path, [fixture_path "atoms/a.md"]⟩
  digest := fun _ => "bytes"

private def proposed_create (path : String) : MutationRequest :=
  ⟨.create (fixture_path path) "bytes", some ByteArray.empty⟩

private def fixture_write : WritePorts where
  read := fixture_read
  before := fun mutation => .ok mutation.before
  apply_once := fun request => ⟨some request.plan.after, .verified request.plan.after⟩

#guard
  (_root_.open_file_read fixture_context fixture_read "trace" (.project fixture_project)).result.isOk &&
  (_root_.open_file_write fixture_context fixture_read "trace" fixture_project).result.isOk &&
  (_root_.read_file fixture_context fixture_read "trace"
    ⟨.project fixture_handle, fixture_path "atoms/a.md"⟩).result.isOk &&
  (_root_.find_files fixture_context fixture_read "trace"
    ⟨.project fixture_handle, fixture_path "atoms"⟩).result.isOk

#guard
  let target := fixture_path "project.md"
  let startup : FileContext := ⟨.engineRuntime, none, [target], fun _ _ => none⟩
  (_root_.open_file_read startup fixture_read "trace" (.startup target)).result.isOk &&
  (_root_.read_file startup fixture_read "trace" ⟨.startup target, target⟩).result.isOk &&
  !(_root_.read_file startup fixture_read "trace" ⟨.startup target, fixture_path "other.md"⟩).result.isOk &&
  !(_root_.open_file_read fixture_context fixture_read "trace" (.startup target)).result.isOk

#guard
  let tested := fun handle path ports => (_root_.read_file fixture_context ports "trace" ⟨.project handle, path⟩).result.isOk
  !tested { fixture_handle with id := "unknown" } (fixture_path "atoms/a.md") fixture_read &&
  !tested fixture_handle (fixture_path "../elsewhere.md") fixture_read &&
  !tested fixture_handle (fixture_path "atoms/a.md")
    { fixture_read with read := fun path => .ok ⟨path, ByteArray.empty, "foreign-digest"⟩ }

#guard
  let proposed := proposed_create "atoms/a.md"
  let reply := _root_.apply_file_effects fixture_context fixture_write "trace" ⟨fixture_handle, [proposed]⟩
  reply.result.isOk && reply.confirmed_effects == proposed.plan.after

#guard
  let first := proposed_create "atoms/a.md"
  let second := proposed_create "atoms/b.md"
  let third := proposed_create "atoms/c.md"
  let apply_once (request : MutationRequest) :=
    if request.plan == second.plan then ⟨none, .failed "Cannot verify the write"⟩
    else fixture_write.apply_once request
  let ports := { fixture_write with apply_once }
  let reply := _root_.apply_file_effects fixture_context ports "trace" ⟨fixture_handle, [first, second, third]⟩
  match reply.result with
  | .error ⟨.internal_error .write_outcome_unknown _, []⟩ => reply.confirmed_effects == first.plan.after
  | _ => false

#guard
  let proposed := proposed_create "atoms/a.md"
  let denied := fun request =>
    let reply := _root_.apply_file_effects fixture_context fixture_write "trace" request
    !reply.result.isOk && reply.confirmed_effects.isEmpty
  denied ⟨{ fixture_handle with mode := .ro }, [proposed]⟩ &&
    denied ⟨fixture_handle, [proposed, proposed]⟩ &&
    denied ⟨fixture_handle, [{ proposed with payload := none }]⟩
