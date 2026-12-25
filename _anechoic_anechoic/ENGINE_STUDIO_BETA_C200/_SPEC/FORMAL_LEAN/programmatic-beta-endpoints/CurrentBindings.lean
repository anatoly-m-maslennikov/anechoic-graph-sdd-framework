import Inventory

namespace Anechoic.Programmatic.Endpoint

def expectedOperations : List String :=
  ["iwe_console_atom_document", "iwe_console_status", "query_check", "query_load", "query_log_get", "query_log_list", "query_page", "query_rebuild", "query_run", "query_saved_list", "query_schema", "view_check", "view_create", "view_duplicate", "view_fetch", "view_focus", "view_get", "view_list", "view_remove", "view_rename", "view_run", "view_save", "view_update", "workbench_status", "workspace_get", "workspace_list", "workspace_open"]

def expectedDirectPaths : List (String × String) :=
  [("check", "query_check"), ("load", "query_load"), ("page", "query_page"), ("rebuild", "query_rebuild"), ("run", "query_run"), ("saved-list", "query_saved_list"), ("schema", "query_schema"), ("status", "workbench_status"), ("view-save", "view_save")]

def expectedApi : List (String × String) :=
  [("GET", "/"), ("GET", "/health"), ("POST", "/"), ("POST", "/selection")]

def expectedAtomTools : List String :=
  ["atom_lifecycle_change_atom_status", "atom_lifecycle_create_update_atom"]

def expectedCreateFields : List String :=
  ["atom_id", "copy", "edit", "expected_updated_at", "remove_relations", "header", "summary", "content"]

def expectedStatusFields : List String :=
  ["atom_id", "target_status", "version"]

end Anechoic.Programmatic.Endpoint
