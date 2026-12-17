open Anechoic.Programmatic Anechoic.Programmatic.RuntimeFormalDispatch
open Anechoic.Programmatic.Endpoint (FormalKind)

private def ready_state : RuntimeState := (run shipped startupInput {} bootstrapReady).getD {}
private def queue : Queue := ⟨runtimeScope, [.model, .structureIdentity], none, 5⟩
private def request : Request := ⟨runtimeScope, .model⟩

#guard (enqueue_discovered_triggers queue
    [⟨runtimeScope.project, .architecture⟩, ⟨runtimeScope.project, .model⟩]).any
    (fun result => result.pending == [.model, .structureIdentity, .architecture])

#guard (enqueue_discovered_triggers queue [⟨"foreign", .model⟩]).isNone

private def witness (owner : Component) (issued : IssuedTrigger) : FormalStartWitness :=
  let basis : BuildBasis := ⟨runtimeScope.project, owner, ["generation"], [], [], none⟩
  ⟨⟨issued.request.scope, issued.attempt_id, basis, .inputChange⟩, owner, startupInput.database, "attempt-commit"⟩

#guard
  let dispatched := _root_.dispatch_processor ready_state queue
    (fun owner issued => .accepted (witness owner issued)) "trace" request
  match dispatched.result with
  | .ok issued => dispatched.queue.pending == [.structureIdentity] &&
      dispatched.queue.in_flight == some issued && issued.attempt_id == 5 && dispatched.queue.next_id == 6 &&
      (settle_owned_trigger dispatched.queue ⟨issued, .projectStructure, .committed⟩).isNone &&
      (settle_owned_trigger dispatched.queue ⟨issued, .projectModel, .unknown "lost"⟩).isNone &&
      (settle_owned_trigger dispatched.queue ⟨issued, .projectModel, .committed⟩).any (·.in_flight.isNone)
  | _ => false

#guard
  let dispatched := _root_.dispatch_processor ready_state queue (fun _ _ => .unknown) "trace" request
  match dispatched.result with
  | .error (.internal_error (.builder_dispatch_unknown 5) "trace") =>
    match (_root_.dispatch_processor ready_state dispatched.queue (fun _ _ => .unknown) "trace" request).result with
    | .error (.invalid_input _) => dispatched.queue.in_flight.isSome && dispatched.queue.pending == [.structureIdentity]
    | _ => false
  | _ => false

#guard
  let got := _root_.dispatch_processor ready_state queue
    (fun _ issued => .accepted (witness .architecture issued)) "trace" request
  match got.result with
  | .error (.internal_error (.builder_dispatch_unknown 5) "trace") => got.queue.in_flight.isSome
  | _ => false

#guard
  let got := _root_.dispatch_processor ready_state queue (fun _ _ => .refused_before_start) "trace" request
  match got.result with
  | .error (.internal_error (.builder_dispatch_refused 5) "trace") =>
    got.queue.in_flight.isNone && got.queue.pending == [.structureIdentity] && got.queue.next_id == 6
  | _ => false

#guard
  let got := _root_.dispatch_processor ready_state queue (fun _ _ => .unknown) "trace"
    { request with kind := .structureIdentity }
  match got.result with
  | .error (.invalid_input _) => got.queue.in_flight.isNone && got.queue.pending == queue.pending
  | _ => false
