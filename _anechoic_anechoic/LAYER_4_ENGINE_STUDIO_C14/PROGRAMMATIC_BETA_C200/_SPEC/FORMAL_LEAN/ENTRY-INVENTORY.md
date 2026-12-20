# Beta Endpoint inventory

This inventory includes later delivery scopes. The
[admission rules](programmatic-beta-endpoints/EndpointAdmission.lean) identify
deferred Endpoints. The Lean declaration links the Contract and Solution for
each Endpoint.
The [Component inventory](programmatic-beta-endpoints/CompleteInventory.lean)
checks complete membership and the Entry cap on all 22 Components.

## Engine Runtime

- `admit_project`. Bind one Project to its admitted Runtime. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L6)
- `start_project`. Start the Project and publish bootstrap readiness. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L8)
- `stop_project`. Settle shutdown of the admitted serving Runtime. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L10)
- `attach_shared_watcher`. Give a Loader the Project watcher for its subscription. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L12)
- `dispatch_processor`. Start one queued Processor invocation on pinned inputs. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L14)
- `find_pending_formal_work`. Find work from changes to formal section hashes. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L16)
- `activate_formal_basis`. Activate the compatible Model, Structure, and Architecture. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L18)
- `reload_project_manifest`. Apply committed Project Manifest settings in a later scope. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L20)
- `request_data_rebuild`. Dispatch one registered data rebuild target. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L22)
- `project_readiness`. Report whether the serving Project has reached readiness. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L24)

## DB Server, DB Adapter, File Adapter

- `create_database`. Provision a new database at the admitted target. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L28)
- `open_database`. Open the admitted database with the selected access mode. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L30)
- `execute_query`. Execute admitted SQL and return the database outcome. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L32)
- `open_read`. Give an admitted DB client a read-only handle. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L34)
- `open_write`. Give an admitted DB client a read/write handle. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L36)
- `read_sql`. Run one scoped read through the DB Adapter. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L38)
- `write_sql`. Run an owned ordered write batch through the DB Adapter. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L40)
- `provision_database`. Forward authorized database creation to the DB Server. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L42)
- `open_file_read`. Give an admitted client read-only Project file access. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L44)
- `open_file_write`. Give an admitted Tool read/write Project file access. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L46)
- `find_files`. Enumerate the files admitted by the handle and selector. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L48)
- `read_file`. Read the exact admitted Project file. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L50)
- `apply_file_effects`. Apply and confirm the admitted file mutations. [Declaration](programmatic-beta-endpoints/RuntimeEntries.lean#L52)

- `health`. Report DB Server readiness to Engine Runtime. [Declaration](programmatic-beta-endpoints/DbServer.lean#L43)

## Source Loaders

- `load_anechoic`. Capture and stage ANECHOIC source and format parse issues. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L6)
- `load_implementation`. Capture and stage code, imports, calls, and parse issues. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L8)

## Processors

- `prepare_schema`. Install the admitted Project database schema. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L20)
- `cleanup_staging`. Remove staging that no retained or in-flight work needs. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L22)
- `apply_retention`. Apply the Project database retention policy. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L24)
- `publish_project_manifest`. Publish validated Project Manifest tables for hot reload. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L26)
- `materialize_current_hashes`. Publish Current hashes of the admitted formal sections. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L27)
- `compileModelAndTemplates`. Publish the validated Project Model and its Templates. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L29)
- `compileStructure`. Publish the Component and Seed identities. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L30)
- `publishToBeGraph`. Publish the architecture and formal to-be graph. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L31)
- `publish_as_is`. Publish the implementation graph from staged code facts. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L32)
- `check_spec_bind`. Compare bound implementation with the governing formal Spec. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L34)
- `publish_atoms_and_relations`. Publish queryable Atoms and Relations. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L35)
- `publish_audit`. Publish audited findings for the admitted coverage. [Declaration](programmatic-beta-endpoints/PipelineEntries.lean#L36)

## Lifecycle Tools

- `atom_lifecycle_create_update_atom`. Create or edit the requested Atom revision. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L10)
- `atom_lifecycle_change_atom_status`. Apply the admitted Atom status transition. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L12)
- `rename_component_directory`. Rename the admitted Component directory and its required references. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L14)
- `edit_spec_bind`. Edit the Spec Bind at the requested carrier. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L15)

## API Backend

- `tool_catalog`. Describe the tools exposed for the admitted Project. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L18)
- `invoke_tool`. Dispatch a registered Tool and return the owner's outcome. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L20)
- `project_selection`. Resolve the caller's Project binding. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L22)
- `health`. Report Backend transport readiness. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L23)
- `discover_tool_metadata`. Read Tool descriptors for discovery. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L24)
- `export_openapi`. Export the admitted Backend API description. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L25)
- `route_workbench`. Forward an IWE Console Services request to its owner. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L26)

## MCP and IWE Console

- `mcp_list_tools`. Present the Backend tools that MCP can expose. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L30)
- `mcp_call_tool`. Forward one admitted client Tool invocation. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L32)
- `open_console`. Open the browser Console for the selected Project. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L34)
- `select_workspace`. Select a Workspace in the current Project. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L35)
- `submit_workspace_action`. Submit a Workspace action to the Backend. [Declaration](programmatic-beta-endpoints/ServiceEntries.lean#L37)

- MCP `health`. Report MCP transport readiness to Engine Runtime. [Declaration](programmatic-beta-endpoints/Mcp.lean#L18)

## IWE Console Services / Queries

- `queryRun`. Run read-only SQL and retain its Result. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L6)
- `queryRunSaved`. Run read-only SQL and save its SQL definition. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L8)
- `queryPage`. Read the requested page of a retained Result. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L10)
- `queryCheck`. Check SQL without retaining a Result. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L11)
- `querySchema`. Read the admitted query schema. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L12)
- `queryRebuild`. Rebuild admitted data, then refresh affected Results. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L13)
- `workbenchStatus "workbench_status" (some "status")`. Report Project data and ingestion status. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L15)
- `workbenchStatus "iwe_console_status" none`. Report status to IWE Console. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L17)
- `atomDocument`. Read the exact admitted Atom document. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L19)
- `viewCheck`. Check SQL selected from the View. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L20)
- `viewFetch`. Read the requested page of the View's Result. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L21)
- `viewRun`. Clear the View and run its SQL. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L23)
- `viewRunSaved`. Clear the View, run its SQL, and save the definition. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L25)

## IWE Console Services / Workspaces

- `workspaceOpen`. Open the session's Project Workspace. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L29)
- `workspaceList`. List available Workspaces. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L30)
- `workspaceGet`. Read the selected Workspace. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L31)
- `viewCreate`. Create an empty View in the Workspace. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L32)
- `viewDuplicate`. Copy a View into the Workspace. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L33)
- `viewList`. List the Workspace Views. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L34)
- `viewGet`. Read one Workspace View. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L35)
- `viewUpdate`. Update the expected View revision. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L36)
- `viewFocus`. Set the active View. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L37)
- `viewRename`. Change the View name. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L38)
- `viewRemove`. Remove the View and settle Result cleanup. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L39)

## IWE Console Services / Saved SQL

- `viewSaveSql`. Save a supplied SQL definition. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L43)
- `queryLoad`. Load a named Bookmark or saved View. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L44)
- `querySavedList`. List saved SQL definitions. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L45)
- `viewSaveExisting`. Save the SQL from an existing View. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L46)

## IWE Console Services / Query logs

- `queryLogList`. List retained query attempts. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L49)
- `queryLogGet`. Read the specified query attempt. [Declaration](programmatic-beta-endpoints/ConsoleEntries.lean#L50)

## Component Seed

- `bootstrap_model`. Project Model supplies the Framework-pinned default Model to Engine Runtime.
  [Seed declaration](programmatic-beta-endpoints/EntryManifest.lean)
