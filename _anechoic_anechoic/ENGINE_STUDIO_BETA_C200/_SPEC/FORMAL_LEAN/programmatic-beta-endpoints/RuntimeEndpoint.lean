import EndpointContracts
import ForegroundTransactions
import RuntimeEntries
import ServingOwnership
import EnabledProjects

namespace Anechoic.Programmatic.RuntimeEndpoint

open FormalSpec

inductive Fault where
  | invalid_settings_basis
  | conflicting_project_binding (project : String)
  | watcher_unavailable
  | loader_start_failed (cause : Anechoic.Foreground.Failure)
  | loader_start_outcome_unknown (scope : RuntimeScope)
  | stop_refused
  | stop_outcome_unknown (scope : RuntimeScope)
  | hash_read_failed (cause : DatabaseFailure)
  | invalid_hash_snapshot
  | builder_dispatch_refused (attempt_id : Nat)
  | builder_dispatch_unknown (attempt_id : Nat)

abbrev Reply (Value : Type) := Except (CallError Fault) Value

def typed_errors (Value : Type) : Api.TypedErrorOutput (Reply Value) where
  Cause := CallError Fault
  mapping := ⟨Except.error, (fun reply => match reply with | .error cause => some cause | _ => none), fun _ => rfl⟩
  witness := .invalid_input "Invalid Runtime request"

def access : Api.Access := {}

structure StartLoadersRequest where
  project_folder : String
  anechoic_folder : String
  project_prefix : String
  deriving DecidableEq, Repr

def StartLoadersRequest.valid (request : StartLoadersRequest) : Bool :=
  !request.project_folder.trimAscii.isEmpty && !request.project_prefix.trimAscii.isEmpty &&
    request.anechoic_folder != "." && request.anechoic_folder != ".." &&
    (request.anechoic_folder.startsWith "." || request.anechoic_folder.startsWith "_") &&
    !request.anechoic_folder.contains '/' && !request.anechoic_folder.contains '\\'

structure StopLoadersRequest where
  project_folder : String

inductive OwnerEffect where
  | bind_project
  | start_project
  | attach_existing_watcher
  | stop_owned_project
  | start_source_loaders
  | stop_source_loaders
  | discover_formal_triggers
  | dispatch_formal_trigger
  | accept_manifest_reload
  deriving DecidableEq

structure Contract (permissions : Api.Access := access) extends Api.IpcContract permissions where
  owner_effect : OwnerEffect

end Anechoic.Programmatic.RuntimeEndpoint
