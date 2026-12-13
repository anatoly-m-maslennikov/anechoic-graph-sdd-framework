import FormalSpecBackend

namespace FormalSpec

def permits_without_elapsed_timeout (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .elapsed_operation_deadline

end FormalSpec
