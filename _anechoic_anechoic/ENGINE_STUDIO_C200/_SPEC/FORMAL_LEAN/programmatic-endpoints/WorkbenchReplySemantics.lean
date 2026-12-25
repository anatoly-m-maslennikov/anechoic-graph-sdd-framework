import SchemaChecks

namespace Anechoic.Programmatic.Endpoint

def workbenchField (object : Value) (name : String) : Option Value :=
  match object with
  | .object fields => (fields.find? (fun field => field.1 == name)).map Prod.snd
  | _ => none

def workbenchText (object : Value) (name : String) : Option String :=
  match workbenchField object name with
  | some (.text value) => some value
  | _ => none

structure WorkbenchPayloadError where
  kind : ResultKind
  faults : List Fault
  message : String
  code : Option String := none

def workbenchPayloadError (spec : Contract) (body : Value) : Option WorkbenchPayloadError :=
  match spec.name with
  | "query_run" | "query_run_saved" | "query_page" | "view_fetch" =>
    (workbenchText body "export_error").map (fun message => ⟨.partiallySucceeded, [.delivery], message, none⟩)
    <|> (workbenchText body "save_error").map (fun message => ⟨.partiallySucceeded, [.io], message, none⟩)
  | "view_run" | "view_run_saved" =>
    if workbenchText body "status" == some "failed" then
      (workbenchText body "error").map (fun message => ⟨.failed, [.sql, .io], message, none⟩)
    else
      (workbenchText body "save_error").map (fun message => ⟨.partiallySucceeded, [.io], message, none⟩)
  | "view_remove" => do
    let error ← workbenchField body "cleanup_error"
    let code ← workbenchText error "code"
    let message ← workbenchText error "message"
    some ⟨.partiallySucceeded, [.cleanup], message, some code⟩
  | _ => none

def coherentWorkspaceReply (body : Value) : Bool :=
  match workbenchField body "views", workbenchText body "active_view_id" with
  | some (.array views), some active =>
    let ids := views.filterMap (fun view => workbenchText view "id")
    ids.length == views.length && ids.all (fun id => !id.isEmpty) && uniqueNames ids &&
      ids.contains active && ((workbenchField body "view_id").isNone ||
        (workbenchText body "view_id").any ids.contains) &&
      (workbenchText body "workspace_id").any (fun id => !id.isEmpty)
  | _, _ => false

def workbenchFailureKindFits (spec : Contract) (kind observed : ResultKind) : Bool :=
  kind == observed ||
    (["view_run", "view_run_saved"].contains spec.name && kind == .partiallySucceeded && observed == .failed)

def validWorkbenchReplyBody (spec : Contract) (kind : ResultKind) (payload : Option Value)
    (error : Option (Fault × String × String)) : Bool :=
  if spec.owner != .workbench then true
  else match payload with
    | none => kind != .partiallySucceeded || spec.name == "query_rebuild"
    | some body =>
      let workspace := ["workspace_open", "workspace_get", "view_create", "view_duplicate",
        "view_list", "view_remove"].contains spec.name
      (!workspace || coherentWorkspaceReply body) &&
      match kind, error, workbenchPayloadError spec body with
      | .succeeded, none, none => true
      | _, some (fault, code, message), some observed =>
        workbenchFailureKindFits spec kind observed.kind && observed.faults.contains fault && message == observed.message &&
          observed.code.all (· == code)
      | _, _, _ => false


def replyEchoesWorkbenchID (body args : Value) (replyField inputField : String) : Bool :=
  (workbenchText args inputField).any fun supplied =>
    !supplied.isEmpty && workbenchText body replyField == some supplied

def workbenchHealthRequested (args : Value) : Bool :=
  match workbenchField args "include_health" with | some (.boolean true) => true | _ => false

def admitsStartupStatus (runtime : RuntimeState) (scope : RuntimeScope)
    (target : Contract) (args : Value) : Bool :=
  runtime.config.any (·.scope == scope) && runtime.foreground.isNone &&
    !([BootStage.stopped, .terminated].contains runtime.stage) &&
    isWorkbenchStatus target && workbenchHealthRequested args

def matchesWorkbenchReplyRequest (spec : Contract) (args : Value) (payload : Option Value) : Bool :=
  if spec.owner != .workbench then true
  else payload.all fun body =>
    let workspace := (spec.input.required.map Prod.fst).contains "workspace_id"
    (!workspace || replyEchoesWorkbenchID body args "workspace_id" "workspace_id") &&
      match spec.name with
      | "workbench_status" | "iwe_console_status" =>
        (workbenchField body "health").isSome == workbenchHealthRequested args
      | "query_page" => replyEchoesWorkbenchID body args "query_id" "query_id"
      | "view_get" | "view_update" | "view_rename" | "view_save_existing" | "view_check" |
        "view_run" | "view_run_saved" | "view_fetch" =>
        replyEchoesWorkbenchID body args "view_id" "view_id"
      | "view_duplicate" =>
        (workbenchText args "view_id").any fun source =>
          !source.isEmpty && (workbenchText body "view_id").any (· != source)
      | "view_focus" => replyEchoesWorkbenchID body args "active_view_id" "view_id"
      | "view_remove" =>
        match workbenchField body "views", workbenchText args "view_id" with
        | some (.array views), some removed =>
          !removed.isEmpty && !(views.any fun view => workbenchText view "id" == some removed)
        | _, _ => false
      | _ => true

def workbenchErrorWitness (spec : Contract) (kind : ResultKind) :
    Option (Value × Fault × String × String) := do
  if spec.owner != .workbench then none else
    let shape ← match spec.output with | .ref name => resolve name | shape => some shape
    let choices := match shape with | .alternatives choices => choices | other => [other]
    choices.findSome? fun choice => do
      let body ← witness 32 choice
      let error ← workbenchPayloadError spec body
      let fault ← error.faults.head?
      if !(workbenchFailureKindFits spec kind error.kind) then none
      else some (body, fault, error.code.getD "test_case", error.message)

end Anechoic.Programmatic.Endpoint
