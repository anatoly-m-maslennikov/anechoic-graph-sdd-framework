import FormalSpecBackend

namespace FormalSpec

def permits_without_application_rollback (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .application_compensation

end FormalSpec
