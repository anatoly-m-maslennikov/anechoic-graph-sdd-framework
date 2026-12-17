import SolutionImports

namespace FormalSpec

inductive PackageRegistry where
  | npm
  | pypi
  | cratesIo
  | duckdbCommunity
  deriving DecidableEq, Repr

structure ImportIdentity where
  registry : PackageRegistry
  package : String
  moduleName : String
  deriving Repr

structure ImportManifest extends ImportIdentity where
  exports : List String
  deriving Repr

structure ImportBinding (contract : ImportManifest) where
  moduleName : String
  exports : List String
  matchesModule : moduleName = contract.moduleName
  matchesExports : exports = contract.exports

def ImportManifest.valid (manifest : ImportManifest) : Bool :=
  !manifest.package.trimAscii.isEmpty && !manifest.moduleName.trimAscii.isEmpty &&
    !manifest.exports.isEmpty && (manifest.exports.eraseDups == manifest.exports) &&
    manifest.exports.all (fun name => !name.trimAscii.isEmpty)

def ImportManifest.exposes (manifest : ImportManifest) (contract : Api.ImportContract access) : Bool :=
  manifest.moduleName == contract.module_name && manifest.exports.contains contract.public_symbol

structure ManifestSupportingEndpoint
    (manifest : ImportManifest) (imports : SolutionImports) (access : Api.Access)
    extends ImportedSupportingEndpoint imports access where
  export_declared : manifest.exposes contract = true

def import_manifests_valid (manifests : List ImportManifest) : Bool :=
  !manifests.isEmpty && manifests.all ImportManifest.valid &&
    ((manifests.map (·.moduleName)).eraseDups == manifests.map (·.moduleName))

def import_manifests_cover (manifests : List ImportManifest) (imports : SolutionImports) : Bool :=
  imports.all fun ref => match ref with
    | .module name => manifests.any (·.moduleName == name)
    | .db_adapter _ | .file_adapter _ => true

open Lean Elab Command Meta in
def check_import_manifest_coverage (module manifests : Name) : CommandElabM Unit := do
  let env ← getEnv
  let some index := env.getModuleIdx? module
    | throwError "Missing compiled imports module {module}"
  for declaration in env.header.moduleData[index]!.constants do
    if imports_attribute.hasTag env declaration.name then
      let covered ← liftTermElabM (show MetaM Bool from do
        let coverage ← mkAppM ``import_manifests_cover #[mkConst manifests, mkConst declaration.name]
        isDefEq coverage (mkConst ``Bool.true))
      unless covered do
        throwError "An imported module in {declaration.name} has no Import Manifest"

end FormalSpec
