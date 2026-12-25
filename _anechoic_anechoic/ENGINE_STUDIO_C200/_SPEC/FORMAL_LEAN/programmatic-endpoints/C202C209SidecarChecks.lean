import Inventory

namespace C202C209SidecarChecks

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

/-- Canonical package bindings for the bounded C202/C209 source slice only.
    This checks structural source identity; it does not prove implementation behavior. -/
structure SidecarBinding where
  owner : Component
  name : String
  endpointId : String
  pin : String
  deriving BEq

def canonicalBindings : List SidecarBinding := [
  ⟨.dbServer, "create_database", "EP1", "AN-S-5339@2"⟩,
  ⟨.dbServer, "open_database", "EP2", "AN-S-5340@3"⟩,
  ⟨.dbServer, "execute_query", "EP3", "AN-S-5341@2"⟩,
  ⟨.dbServer, "health", "EP4", "AN-S-5418@1"⟩,
  ⟨.dbAdapter, "provision_database", "EP5", "AN-S-5346@2"⟩,
  ⟨.dbAdapter, "open_read", "EP6", "AN-S-5342@2"⟩,
  ⟨.dbAdapter, "open_write", "EP7", "AN-S-5343@2"⟩,
  ⟨.dbAdapter, "read_sql", "EP8", "AN-S-5344@2"⟩,
  ⟨.dbAdapter, "write_sql", "EP9", "AN-S-5345@2"⟩
]

structure ObservedSource where
  binding : SidecarBinding
  packageName : String
  entryName : String
  sourceName : String
  firstLine : Nat
  lastLine : Nat

def observesCanonicalBindings (observed : List ObservedSource) : Bool :=
  observed.map (·.binding) == canonicalBindings && observed.all fun source =>
    source.entryName == source.binding.name &&
      source.packageName == source.binding.name &&
      (if source.binding.owner == .dbAdapter then
        source.sourceName == source.binding.name ++ "__shared.py"
      else source.sourceName == "mod.rs") &&
      source.firstLine > 0 && source.firstLine ≤ source.lastLine

#guard (canonicalBindings.map (·.name)).eraseDups.length == 9
#guard canonicalBindings.all (fun binding =>
  (findEndpoint binding.owner binding.name).isSome) == true
#guard dbServerEndpoints.map Contract.name ==
  ["create_database", "open_database", "execute_query", "health"]
#guard dbAdapterEndpoints.map Contract.name ==
  ["open_read", "open_write", "read_sql", "write_sql", "provision_database"]

end C202C209SidecarChecks
