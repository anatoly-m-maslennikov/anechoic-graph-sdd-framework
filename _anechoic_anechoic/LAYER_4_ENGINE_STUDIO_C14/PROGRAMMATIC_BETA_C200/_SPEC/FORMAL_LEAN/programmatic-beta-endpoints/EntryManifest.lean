import ComponentContracts

namespace Anechoic.Programmatic.Endpoint

structure ApiGroupManifest where
  owner : Component
  name : String
  purpose : String
  members : List Contract
  deriving BEq, Repr

def ApiGroupManifest.solution (group : ApiGroupManifest) : List Step :=
  if group.members.isEmpty then [] else [.bindExactScope, .dispatchToOwner, .settleOwnerReply]

structure SeedContract where
  consumer : Component
  sourceVersion : String
  modelPin : String
  deriving BEq, Repr

structure SeedManifest where
  identity : EndpointIdentity
  purpose : String
  consumer : Component
  solution : List Step
  deriving BEq, Repr

def bootstrapModelSeed : SeedManifest :=
  ⟨⟨.projectModel, "bootstrap_model"⟩,
   "Supply the default Model for the first usable Project generation.",
   .engineRuntime, [.checkAdmittedGrant, .loadShippedModel, .checkReceipts]⟩

def seedContract (seed : SeedManifest) (framework : InstalledFramework) : SeedContract :=
  ⟨seed.consumer, framework.version, framework.bootstrapModel⟩

def admitsBootstrapSeed (framework : InstalledFramework) (observed : SeedContract) : Bool :=
  !framework.version.isEmpty && !framework.bootstrapModel.isEmpty &&
  observed == seedContract bootstrapModelSeed framework

def seedEntries (component : Component) : List SeedManifest :=
  if component == bootstrapModelSeed.identity.owner then [bootstrapModelSeed] else []

end Anechoic.Programmatic.Endpoint
