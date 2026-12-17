namespace FormalSpec.Api

inductive SchemaDefinition where
  | table (name : String)
  | view (name : String)
  deriving DecidableEq

end FormalSpec.Api
