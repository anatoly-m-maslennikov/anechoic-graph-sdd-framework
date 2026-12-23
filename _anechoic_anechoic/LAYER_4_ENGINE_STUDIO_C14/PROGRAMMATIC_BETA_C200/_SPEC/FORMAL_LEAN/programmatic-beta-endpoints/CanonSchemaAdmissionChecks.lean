import OwnedSchemaAdmission
import DbAdapter

namespace Anechoic.SchemaInstallation.Owned

private def caller (owner : String) : TrustedCaller := ⟨owner, "project", owner ++ "/writer"⟩

private def request (owner : String) : Request :=
  ⟨owner, "project", ⟨owner ++ "/writer", owner, "project"⟩,
    (requiredRegularCanonObjects owner).map fun table => ⟨table, owner⟩⟩

#guard ["C213", "C214", "C215"].all fun owner =>
  admitsRegularCanon (caller owner) (request owner) && !admits (caller owner) (request owner)
#guard ["C201", "C204"].all fun owner => !admitsRegularCanon (caller owner) (request owner)
#guard !admitsRegularCanon (caller "C215") (request "C214")
#guard let structureRequest := request "C214"; !admitsRegularCanon (caller "C214")
  { structureRequest with writer := (request "C215").writer }
#guard let structureRequest := request "C214"; !admitsRegularCanon (caller "C214")
  { structureRequest with declarations := structureRequest.declarations.drop 1 ++ (request "C215").declarations.take 1 }
#guard let model := request "C213"; !admitsRegularCanon (caller "C213")
  { model with declarations := (requiredObjects "C213").map fun table => ⟨table, "C213"⟩ }

open Anechoic.Programmatic.Endpoint (namedInternalBatch)
#guard namedInternalBatch .projectStructure "prepare_schema" && namedInternalBatch .architecture "prepare_schema"
#guard !namedInternalBatch .projectStructure "publishToBeGraph" && !namedInternalBatch .architecture "compileStructure"

end Anechoic.SchemaInstallation.Owned
