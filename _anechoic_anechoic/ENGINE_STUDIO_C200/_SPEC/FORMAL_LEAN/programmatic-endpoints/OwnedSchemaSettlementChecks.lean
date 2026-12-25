import c201_solution
import ForegroundPipelineFixtures

open Anechoic.Foreground Anechoic.SchemaInstallation Anechoic.SchemaInstallation.Owned
open ForegroundPipelineFixtures

private def installed : InstalledCatalog :=
  ⟨"stage-one", "pinned", (["C211", "C217", "C213"].flatMap requiredObjects).map
    fun item => ⟨item, "CREATE TABLE " ++ item.qualifiedName ++ " (x INT);",
      "CREATE TABLE " ++ item.qualifiedName ++ "(x INTEGER);"⟩⟩

private def settle (owner : String) : PipelineReply PreparedOwner :=
  let database := { fixture_database with writer := { fixture_database.writer with connection_id := owner ++ "-writer" } }
  let id := database.writer.connection_id
  let project := database.scope.project
  let req : PrepareOwned :=
    ⟨⟨database.scope, owner, installed.schema_version, installed.basis⟩,
      ⟨owner, project, ⟨id, owner, project⟩, (requiredObjects owner).map (⟨·, owner⟩)⟩⟩
  prepare database ⟨owner, project, id⟩ installed commit_fixture "trace" req

#guard ["C211", "C217", "C213"].all fun id =>
  (settle id).result.toOption.any fun receipt =>
    let writer := { fixture_database.writer with connection_id := id ++ "-writer" }
    let wrong := { writer with connection_id := "unissued" }
    let foreign := { fixture_database.scope with project := "foreign" }
    accepts_owner_setup fixture_database.scope fixture_database id writer receipt &&
      !(accepts_owner_setup fixture_database.scope fixture_database id wrong receipt) &&
      !(accepts_owner_setup foreign fixture_database id writer receipt) &&
      !(accepts_owner_setup fixture_database.scope fixture_database "C204" writer receipt)

#guard (settle "C204").result.toOption.isNone
