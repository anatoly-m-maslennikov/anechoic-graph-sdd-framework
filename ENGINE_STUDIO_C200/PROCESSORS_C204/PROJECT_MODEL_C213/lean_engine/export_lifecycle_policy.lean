import C213

open Lean Anechoic.Model

private def groupName : Atom.Header.Revision.StatusGroup → String
  | .preparation => "preparation"
  | .editing => "editing"
  | .ready_for_activation => "ready_for_activation"
  | .current => "current"
  | .open => "open"
  | .complete => "complete"
  | .archived => "archived"

private def rolePolicy (lifecycle : LifecycleDeclaration) : Except String (String × Json) := do
  let some family := atom_role_family lifecycle.atom_role
    | throw s!"No family for role {lifecycle.atom_role}"
  let statuses := atom_status_groups_for_role lifecycle.atom_role
  let statusJson := Json.mkObj (statuses.map fun (status, group) => (status, .str (groupName group)))
  let moves := statuses.map fun (source, _) =>
    (source, Json.mkObj (statuses.filterMap fun (target, _) => do
      let edge ← find_lifecycle_transition lifecycle source target
      some (target, Json.mkObj [
        ("archive_replaced_revisions", .bool edge.archive_replaced_revisions),
        ("validate_revision", .bool (transition_requires_revision_validation family edge))])))
  let current := statuses.filterMap fun (status, _) =>
    if atom_status_in_group family status .current then some (.str status) else none
  let editable := statuses.filterMap fun (status, _) =>
    if atom_revision_editable family (lifecycle.atom_role == TicketAtomRole.asset.role_name) status
    then some (.str status) else none
  return (lifecycle.atom_role, Json.mkObj [("statuses", statusJson), ("moves", Json.mkObj moves),
    ("current_statuses", .arr current.toArray), ("editable_statuses", .arr editable.toArray)])

private def policy : Except String Json := do
  let roles ← atom_revision_lifecycles.mapM rolePolicy
  return Json.mkObj [("roles", Json.mkObj roles)]

def main (args : List String) : IO Unit := do
  let result ← IO.ofExcept policy
  let output := result.pretty ++ "\n"
  match args with
  | [] => IO.print output
  | ["--check", path] =>
    unless (← IO.FS.readFile path) == output do
      throw (IO.userError s!"Lifecycle policy differs: {path}")
  | _ => throw (IO.userError "Usage: export_lifecycle_policy [--check PATH]")
