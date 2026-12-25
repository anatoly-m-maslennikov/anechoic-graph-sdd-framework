import FileAdapterReadSolution

namespace Anechoic.LocalFiles

open FormalSpec Anechoic.Programmatic

structure WritePorts where
  read : ReadPorts
  before : FileMutation → Except FileFailure (List FileEffect)
  apply_once : MutationRequest → FileEditReceipt

private def matches_payload (ports : WritePorts) (requested : MutationRequest) : Bool :=
  match requested.plan, requested.payload with
  | .move .., none => true
  | .create _ digest, some bytes | .edit _ _ digest, some bytes => ports.read.digest bytes == digest
  | _, _ => false

def admits_plan (context : FileContext) (ports : WritePorts) (request : ApplyRequest) : Bool :=
  let paths := request.mutations.flatMap fun entry => entry.plan.paths.map (·.canonicalPath)
  request.handle.mode == .rw && !request.mutations.isEmpty && paths.eraseDups.length == paths.length &&
    request.mutations.all fun mutation =>
      mutation.plan.hasDigests && matches_payload ports mutation &&
      mutation.plan.paths.all (fun path =>
        admits_project_path context ports.read request.handle path mutation.plan.access)

private def observe_mutation (ports : WritePorts) (trace : String) (mutation : MutationRequest) :
    Except (CallError FileFailure) FileEditReceipt :=
  match ports.before mutation.plan with
  | .error cause => .error (.internal_error cause trace)
  | .ok before =>
    if before != mutation.plan.before then
      .error (.internal_error (.preflight_failed "File state changed before the requested mutation") trace)
    else
      let observed := ports.apply_once mutation
      if confirmsMutation mutation.plan observed then .ok observed
      else
        match observed.outcome with
        | .failed diagnostic =>
          if observed.readBack == some before && !diagnostic.trimAscii.isEmpty then
            .error (.internal_error (.write_failed diagnostic) trace)
          else .error (.internal_error .write_outcome_unknown trace)
        | _ => .error (.internal_error .write_outcome_unknown trace)

def apply_ordered (ports : WritePorts) (trace : String) (mutations : List MutationRequest)
    (completed : List FileEditReceipt := []) (confirmed : List FileEffect := []) :
    FileReply (List FileEditReceipt) :=
  match mutations with
  | [] => .ok completed.reverse confirmed.reverse
  | mutation :: rest =>
    match observe_mutation ports trace mutation with
    | .ok result => apply_ordered ports trace rest (result :: completed) (mutation.plan.after.reverse ++ confirmed)
    | .error error => .fail error confirmed.reverse

def apply_type (contract : Api.ImportContract access) : Type :=
  FileContext → WritePorts → String → contract.input.parameters → contract.output

end Anechoic.LocalFiles
