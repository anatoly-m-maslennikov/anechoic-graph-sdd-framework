"""Shared constants and event builders for standalone C115 fixtures."""

STARTUP = "/database/startup-publication"
ATOM = "/database/atom-publication"
BASIS = "/database/atom-basis"
CATALOG = "/database/lifecycle-catalog"
LOOKUP = "/database/lifecycle-atom-path"
REBUILD_BASIS = "/database/rebuild-basis"
REBUILD = "/database/rebuild-publication"
REBUILD_CREDENTIALS = {
    REBUILD_BASIS: ("C45", "rebuild_basis", "8" * 32),
    REBUILD: ("C45", "rebuild_publication", "9" * 32),
}

CREDENTIALS = {
    STARTUP: ("C45", "startup_publication", "1" * 32),
    ATOM: ("C45", "atom_publication", "2" * 32),
    BASIS: ("C45", "atom_basis", "3" * 32),
    CATALOG: ("C111", "select", "4" * 32),
}

WORKBENCH = "/database"
WORKBENCH_TOKEN = "5" * 32
SAVE_TOKEN = "6" * 32
WORKBENCH_OPERATIONS = [
    "run",
    "page",
    "check",
    "schema",
    "load",
    "saved_list",
    "query_log_list",
    "query_log_get",
    "workspace_open",
    "workspace_list",
    "workspace_get",
    "view_create",
    "view_duplicate",
    "view_list",
    "view_get",
    "view_update",
    "view_run",
    "view_check",
    "view_fetch",
    "view_focus",
    "view_rename",
    "view_remove",
]
SAVE_OPERATIONS = ["run_save", "view_run_save", "save_view", "view_save"]


def event(operation, old_path=None, new_path=None):
    return {"operation": operation, "old_path": old_path, "new_path": new_path}


def scope(*events, directories=(), full=False, archive=False):
    return {
        "events": list(events),
        "directories": list(directories),
        "full": full,
        "archive": archive,
    }
