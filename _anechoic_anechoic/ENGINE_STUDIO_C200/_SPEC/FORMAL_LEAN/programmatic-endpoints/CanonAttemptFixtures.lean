import CanonAttemptStore

namespace CanonAttemptFixtures

open Anechoic.Programmatic Anechoic.CanonAttempt
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)

def work : Component → FormalWork
  | .projectModel => .model "source" "templates"
  | .projectStructure => .structure "model" "source"
  | _ => .architecture "model" "structure" "source"

def invocation (scope : RuntimeScope) (owner : Component) (attempt_id : Nat) : Invocation :=
  let inputs : FormalQueuedInputs := ⟨"manifest", work owner⟩
  ⟨scope, attempt_id, ⟨scope.project, owner, ["generation"], [], [], some inputs⟩, .inputChange⟩

def commit (request : TransactionRequest) : DatabaseReply CommitReceipt :=
  ⟨.done, .ok ⟨request.connection, request.transaction_id, request.transaction_id ++ "/native"⟩, []⟩

def store (scope : RuntimeScope) (target : DatabaseTarget) : Store :=
  ⟨⟨scope, ⟨⟨"/project/atoms.duckdb"⟩, "db-server", "writer"⟩⟩, target, commit⟩

end CanonAttemptFixtures
