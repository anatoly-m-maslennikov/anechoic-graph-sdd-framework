import Manifest

namespace Anechoic.Programmatic.Endpoint

def digest : Shape := .text

def scopeFields : List (String × Shape) :=
  [("project", .text), ("runtime", .text), ("instance_id", .text)]

def runtimeScopeField : String × Shape := ("scope", .record scopeFields [])

def generationFields : List (String × Shape) :=
  [("generation", digest), ("coverage", strings)]

def buildFields : List (String × Shape) :=
  [("job_id", .text), ("anechoic_generation", digest), ("manifest_sha256", digest)]

def formalBasisFields : List (String × Shape) :=
  [("model_sha256", digest), ("structure_sha256", digest), ("architecture_sha256", digest)]

def pathsAndPins : Shape := .array (.record [("path", .text), ("sha256", digest)] [])

def fileEffectShape (operations : List String) : Shape := .record
  [("path", .text), ("operation", .enum operations), ("sha256", nullable digest)]
  [("previous_path", .text)]

def proposedFileEffects : Shape := .nonemptyArray (fileEffectShape ["create", "edit", "move"])

def observedFileEffects : Shape := .array (fileEffectShape ["create", "edit", "move", "remove"])

def editReceipt : Shape := .record
  [("effects", .nonemptyArray (fileEffectShape ["create", "edit", "move", "remove"])),
   ("read_back", .literalBool true)] []

def rows : Shape := .array (.array .json)

def sqlStatement : Shape := .record [("sql", .text)] [("parameters", .array .json)]

def sqlData : Shape := .record [("column_names", strings), ("rows", rows)] []

def sqlCommitReceipt : Shape := .record
  [("connection_id", .text), ("transaction_id", .text), ("commit_id", .text),
   ("settlement", .literal "committed")] []

def boundTable : Shape := .record [("table", .text), ("generation", digest)] []

def errorRecord : Shape := .record [("code", .text), ("message", .text)] []

def tableReceipt : Shape := .record
  [("job_id", .text), ("outputs", .array boundTable), ("input_sha256", digest)] []

def invocationFields : List (String × Shape) :=
  [("name", .text), ("arguments", nullable (.dictionary .json)),
   ("session_id", nullable .text), ("public_base_url", nullable .text)]

def projectReceipt : Shape := .record [("prefix", .text), ("instance_id", .text)] []

def publicResult : Shape := .record [("result", .json), ("project", projectReceipt)] []

def toolDescriptor : Shape := .record [("name", .text), ("inputSchema", .dictionary .json)]
  [("description", .text), ("outputSchema", .dictionary .json)]

def formalHashRow : Shape := .record
  [("atom_id", .text), ("section", .enum ["identity", "boundaries", "access", "contract", "solution", "formal_endpoints", "formal_claim"]),
   ("hash", digest), ("updated_at", .text)] []

end Anechoic.Programmatic.Endpoint
