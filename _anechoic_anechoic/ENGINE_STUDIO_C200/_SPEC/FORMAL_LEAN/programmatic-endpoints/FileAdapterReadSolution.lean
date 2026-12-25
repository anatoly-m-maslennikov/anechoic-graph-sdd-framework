import FileAdapterTypes

namespace Anechoic.LocalFiles

open FormalSpec Anechoic.Programmatic

structure FileContext where
  caller : Component
  project : Option ProjectOpen
  startup_paths : List PathBinding
  authorize : PathBinding → Anechoic.Programmatic.Access → Option (Grant × AccessRequest)

structure ReadPorts where
  open_project : ProjectOpen → Mode → Except FileFailure FileHandle
  lookup : String → Option FileHandle
  -- Canonicalize the location even when the leaf is absent, for find and create.
  resolve : PathBinding → Option PathBinding
  read : PathBinding → Except FileFailure FileReadResult
  find : PathBinding → Except FileFailure FindResult
  digest : ByteArray → String

def admits_startup_path (context : FileContext) (path : PathBinding) : Bool :=
  context.caller == .engineRuntime && context.startup_paths.contains path &&
    !path.root.isEmpty && canonicalRelativePath path.canonicalPath

def issued_for (context : FileContext) (request : ProjectOpen) (mode : Mode) (handle : FileHandle) : Bool :=
  !handle.id.trimAscii.isEmpty && handle.project == request.scope.project &&
    handle.runtime == request.scope.runtime && handle.instanceId == request.scope.instanceId &&
    handle.caller == context.caller && handle.root == request.root && handle.mode == mode

def open_project_handle (context : FileContext) (ports : ReadPorts) (trace : String)
    (mode : Mode) (request : ProjectOpen) : FileReply FileHandle :=
  let action := if mode == .ro then Access.fileRead else .fileEdit
  if context.project == some request && permitsCaller context.caller action &&
      [request.root, request.scope.project, request.scope.runtime, request.scope.instanceId].all
        (fun field => !field.trimAscii.isEmpty) then
    match ports.open_project request mode with
    | .ok handle =>
      if issued_for context request mode handle then .ok handle else .fail (.internal_error .open_refused trace)
    | .error cause => .fail (.internal_error cause trace)
  else .fail (.invalid_input "Expected a file root admitted for this caller and mode")

def admits_project_path (context : FileContext) (ports : ReadPorts) (handle : FileHandle)
    (path : PathBinding) (action : Anechoic.Programmatic.Access) : Bool :=
  (do
    let project ← context.project
    let (grant, request) ← context.authorize path action
    if ports.lookup handle.id != some handle || ports.resolve path != some path ||
        !issued_for context project handle.mode handle ||
        request.action != action then return false
    if action == Anechoic.Programmatic.Access.fileFind && path.canonicalPath.isEmpty then
      return handle.root == path.root && request.scope.target == path.scope &&
        request.scope.caller == handle.caller && request.scope.project == handle.project &&
        request.scope.runtime == handle.runtime && request.scope.instanceId == handle.instanceId &&
        admits grant request
    return admitsPath handle handle.id grant request path).getD false

def admits_read (context : FileContext) (ports : ReadPorts) (request : ReadRequest)
    (action : Anechoic.Programmatic.Access) : Bool :=
  match request.session with
  | .startup target => request.path == target && admits_startup_path context target &&
      ports.resolve target == some target
  | .project handle => admits_project_path context ports handle request.path action

def observe_read (ports : ReadPorts) (path : PathBinding) (trace : String) : FileReply FileReadResult :=
  match ports.read path with
  | .error cause => .fail (.internal_error cause trace)
  | .ok observed =>
    if observed.path == path && !observed.digest.trimAscii.isEmpty &&
        observed.digest == ports.digest observed.content then .ok observed
    else .fail (.internal_error .invalid_readback trace)

def observe_find (context : FileContext) (ports : ReadPorts) (request : ReadRequest) (trace : String) :
    FileReply FindResult :=
  match ports.find request.path with
  | .error cause => .fail (.internal_error cause trace)
  | .ok observed =>
    if observed.directory == request.path && observed.paths.all (fun path =>
      admits_read context ports { request with path } .fileFind &&
      (request.path.canonicalPath.isEmpty || path == request.path ||
        path.canonicalPath.startsWith (request.path.canonicalPath ++ "/"))) then .ok observed
    else .fail (.internal_error .invalid_readback trace)

def open_read_type (contract : Api.ImportContract access) : Type :=
  FileContext → ReadPorts → String → contract.input.parameters → contract.output

end Anechoic.LocalFiles
