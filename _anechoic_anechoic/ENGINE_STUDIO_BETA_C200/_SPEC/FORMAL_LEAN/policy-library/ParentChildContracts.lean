import EndpointContracts

namespace FormalSpec.Api

def Access.within (child ceiling : Access) : Bool :=
  child.imports.all ceiling.imports.contains &&
  child.calls.all ceiling.calls.contains &&
  child.db.ro.all ceiling.db.ro.contains &&
  child.db.rw.all ceiling.db.rw.contains &&
  child.db.request_effects.all ceiling.db.request_effects.contains &&
  child.db.definitions.all ceiling.db.definitions.contains

structure ChildAccessLimit where
  parent : String
  child : String
  ceiling : Access

def ChildAccessLimit.admits (limit : ChildAccessLimit)
    (parent_of : String → Option String) (child : String) (access : Access) : Bool :=
  limit.child == child && parent_of child == some limit.parent &&
  access.valid && limit.ceiling.valid && access.within limit.ceiling

end FormalSpec.Api
