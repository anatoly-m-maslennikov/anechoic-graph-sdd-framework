namespace Anechoic.Programmatic

structure RuntimeScope where
  project : String
  runtime : String
  instanceId : String
  deriving DecidableEq, Repr

/-- Digests of the complete declaration sets used by the formal build.
    Each digest covers data and membership, including the empty set. -/
structure FormalDeclaredHashes where
  modelManifests : String
  templates : String
  componentIdentities : String
  architectureDeclarations : String
  deriving DecidableEq, Repr

def FormalDeclaredHashes.valid (hashes : FormalDeclaredHashes) : Bool :=
  [hashes.modelManifests, hashes.templates, hashes.componentIdentities,
    hashes.architectureDeclarations].all (fun hash => !hash.isEmpty)

/-- Engine Runtime reads these hashes from one admitted committed source
    generation and compares them in the same activation decision. -/
structure FormalActivationInputs where
  scope : RuntimeScope
  manifest : String
  generation : String
  hashes : FormalDeclaredHashes
  deriving DecidableEq, Repr

end Anechoic.Programmatic
