import ParentChildContracts

open FormalSpec.Api

private def child_access : Access :=
  { imports := [.db_adapter .rw], db.rw := ["canon.model"] }

private def limit : ChildAccessLimit where
  parent := "C0"
  child := "C2"
  ceiling := { imports := [.db_adapter .ro, .db_adapter .rw], db.rw := ["canon.model"] }

private def parent_of (id : String) : Option String :=
  if id == "C2" then some "C0" else none

#guard limit.admits parent_of "C2" child_access
#guard !limit.admits (fun _ => none) "C2" child_access &&
  !limit.admits parent_of "C3" child_access
#guard !({ db := { rw := ["canon.foreign"] } } : Access).within limit.ceiling &&
  !({ db := { ro := ["canon.model"] } } : Access).within limit.ceiling &&
  !({ imports := [.file_adapter .rw] } : Access).within limit.ceiling &&
  !({ calls := [⟨"C9", "write"⟩] } : Access).within limit.ceiling
