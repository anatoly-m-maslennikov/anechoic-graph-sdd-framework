import StudioShapes

namespace Anechoic.Programmatic.Endpoint

def open_file_read : Contract :=
  contract .fileAdapter "open_file_read" .adaptFiles .library [.component .engineRuntime, .component .anechoicLoader, .component .implementationLoader, .component .atomLifecycle, .component .componentLifecycle, .component .specBindLifecycle]
    { required := [("root", .text), ("credential_ref", .text)] } (.record [("handle", .text), ("mode", .literal "RO")] [])
    [success, failure [.io]]

def open_file_write : Contract :=
  contract .fileAdapter "open_file_write" .adaptFiles .library [.component .atomLifecycle, .component .componentLifecycle, .component .specBindLifecycle]
    { required := [("root", .text), ("credential_ref", .text)] } (.record [("handle", .text), ("mode", .literal "RW")] [])
    [success, failure [.io]]

def find_files : Contract :=
  contract .fileAdapter "find_files" .adaptFiles .library [.component .engineRuntime, .component .anechoicLoader, .component .implementationLoader, .component .atomLifecycle, .component .componentLifecycle, .component .specBindLifecycle]
    { required := [("handle", .text), ("directory", .text)] } (.record [("paths", strings)] [])
    [success, failure [.sourceRead]]

def read_file : Contract :=
  contract .fileAdapter "read_file" .adaptFiles .library [.component .engineRuntime, .component .anechoicLoader, .component .implementationLoader, .component .atomLifecycle, .component .componentLifecycle, .component .specBindLifecycle]
    { required := [("handle", .text), ("path", .text)] } (.record [("path", .text), ("sha256", .text), ("bytes", .array (.range 0 255))] [])
    [success, failure [.sourceRead]]

private def fileMutationInput : Shape :=
  let atPath := [("path", Shape.text), ("sha256", digest)]
  .nonemptyArray (.alternatives [
    .record (("operation", .literal "create") :: atPath) [],
    .record (("operation", .literal "edit") :: atPath) [],
    .record (("operation", .literal "move") :: ("previous_path", .text) :: atPath) []])

def apply_file_effects : Contract :=
  contract .fileAdapter "apply_file_effects" .adaptFiles .library [.component .atomLifecycle, .component .componentLifecycle, .component .specBindLifecycle]
    { required := [("handle", .text),
        ("expected", .nonemptyArray (.record [("path", .text), ("sha256", nullable digest)] [])),
        ("effects", fileMutationInput), ("payloads", .dictionary (.array (.range 0 255)))] }
    editReceipt
    [success [.file], failure [.conflict, .io],
     partialResult [.conflict, .io, .outcomeUnknown] [.file], uncertainty]

def fileAdapterEndpoints : List Contract := [open_file_read, open_file_write, find_files, read_file, apply_file_effects]

end Anechoic.Programmatic.Endpoint
