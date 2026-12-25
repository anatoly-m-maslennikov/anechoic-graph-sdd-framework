import FileAdapter
import FileAuthority
import RoutePolicy

namespace Anechoic.Programmatic.Endpoint

/-- The File Adapter supplies the canonical plan and the on-disk preflight.
    For creates and edits, the adapter checks the declared digest against the
    supplied bytes before constructing the plan. For a move, it checks the
    declared digest against the verified source. -/
def admitsFileEdit (grant : EndpointGrant) (project : Scope) (handle : FileHandle) (handleId : String)
    (resourceGrant : Grant) (request : AccessRequest) (plan : FileMutation) (before : List FileEffect) : Bool :=
  let fileScope := request.scope
  let actor := Principal.component fileScope.caller
  project == ⟨fileScope.project, fileScope.runtime, fileScope.instanceId⟩ &&
    admits apply_file_effects grant project actor .fileAdapter apply_file_effects.name &&
    admitsMutation handle handleId resourceGrant request plan before

end Anechoic.Programmatic.Endpoint
