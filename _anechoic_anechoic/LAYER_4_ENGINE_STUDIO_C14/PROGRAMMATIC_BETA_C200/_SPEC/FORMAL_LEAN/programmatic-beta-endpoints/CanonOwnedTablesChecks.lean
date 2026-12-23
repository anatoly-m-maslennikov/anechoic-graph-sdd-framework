import CanonOwnedTables

namespace Anechoic.Programmatic.Endpoint.CanonOwnedTables

private def operations : List Mutation := [.create, .alter, .write]

example : (builders.flatMap Builder.tables).length = 15 := by decide
example : (builders.flatMap Builder.tables).Nodup := by decide

#guard builders.all fun builder => operations.all fun operation =>
  admitsTargets builder.componentId operation builder.tables

#guard builders.all fun issuer => builders.all fun other => issuer == other ||
  operations.all fun operation => other.tables.all fun foreign =>
    !admitsTargets issuer.componentId operation (issuer.tables ++ [foreign])

#guard ["C201", "C204"].all fun issuer => operations.all fun operation =>
  (builders.flatMap Builder.tables).all fun table => !admitsTargets issuer operation [table]

#guard builders.all fun builder =>
  ["canon.ops_canon_applied", "canon.ops_canon_attempts", "canon.ops_canon_compile_issues"].all fun obsolete =>
    operations.all fun operation => !admitsTargets builder.componentId operation [obsolete]

#guard runtimeReads == ["atom_processor.mrt_current_hashes", "canon.ops_model_applied",
  "canon.ops_structure_applied", "canon.ops_formal_spec_applied"]

end Anechoic.Programmatic.Endpoint.CanonOwnedTables
