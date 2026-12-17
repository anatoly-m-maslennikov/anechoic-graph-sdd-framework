import project.anechoic_solution
import Intake
import Services

namespace Anechoic.Programmatic

structure ManifestContract where
  access : Work → Bool
  api : ContractKind

structure ComponentManifest where
  identity : Identity
  contract : ManifestContract

def manifest (component : Component) : ComponentManifest :=
  { identity := identity component
    contract := ⟨permitsWork component, contractKind component⟩ }

end Anechoic.Programmatic
