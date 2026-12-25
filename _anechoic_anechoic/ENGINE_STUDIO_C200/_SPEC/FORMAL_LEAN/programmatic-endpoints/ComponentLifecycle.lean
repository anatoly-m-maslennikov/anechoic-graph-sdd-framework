import LifecycleFilePlan

namespace Anechoic.Programmatic.Endpoint

/-- Private candidate. Registration requires authority for this operation and its carrier layout. -/
def rename_component_directory : Contract :=
  contract .componentLifecycle "rename_component_directory" .componentLifecycle .internal
    [.component .engineRuntime]
    { required := [("component_id", .text), ("source", .text), ("destination", .text),
        ("manifest_sha256", digest), ("expected_source_sha256", digest)] }
    (lifecycleReceipt ["move"]) (lifecycleFileCases false)

structure ComponentRenamePlan where
  componentId : String
  manifest : PathBinding
  manifestDigest : String
  source : PathBinding
  destination : PathBinding
  expectedSourceDigest : String
  deriving DecidableEq, Repr

def ComponentRenamePlan.mutation (rename : ComponentRenamePlan) : FileMutation :=
  .move rename.source rename.destination rename.expectedSourceDigest

/-- The Component identity and placement must be validated against this exact manifest read. -/
def ComponentRenamePlan.matches (rename : ComponentRenamePlan) (manifestRead : FileEffect)
    (plan : List FileMutation) : Bool :=
  !rename.componentId.isEmpty && !rename.manifestDigest.isEmpty && !rename.expectedSourceDigest.isEmpty &&
  manifestRead == ⟨rename.manifest.canonicalPath, .present rename.manifestDigest⟩ &&
  plan == [rename.mutation]

def componentLifecycleEndpoints : List Contract := [rename_component_directory]

end Anechoic.Programmatic.Endpoint
