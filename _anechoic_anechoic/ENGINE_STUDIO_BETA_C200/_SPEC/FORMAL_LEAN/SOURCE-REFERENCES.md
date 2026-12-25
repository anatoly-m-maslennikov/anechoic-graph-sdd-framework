# Programmatic Beta source references

Each row pins a commit, blob, path, and inspected lines.

## Import implementations

- DuckDB provides the C202 connection and query binding. The predecessor C115 Rust kernel supplies the existing source evidence. [DuckDB C API](https://duckdb.org/docs/stable/clients/c/overview)
- DuckPGQ provides the separate SQL property graph binding. [DuckDB graph queries](https://duckdb.org/docs/current/guides/sql_features/graph_queries) · [DuckPGQ extension](https://duckdb.org/community_extensions/extensions/duckpgq)
- CodeGraph provides the C212 source indexing binding. [CodeGraph API](https://github.com/colbymchenry/codegraph/blob/main/site/src/content/docs/reference/api.md)

## 472becbc3380d726bad3a0922d8e1cccdd919904

- **Kernel RO and query-local DB**. Blob `dc3125724574798ef3f45c4c01dd02e07307cf1d`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/main.rs`, lines 354, 361, 381, 534, 565.
- **Kernel candidate private dispatch**. Blob `dc3125724574798ef3f45c4c01dd02e07307cf1d`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/main.rs`, lines 80, 81, 82.
- **Creation under supervisor config**. Blob `e69b73d8584b6a6583403993f9ed5d9ac7cceb0f`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/multi_database.rs`, lines 94, 203.
- **Read-only result cache and formatting**. Blob `d6354ee34e5c35c769928d035565012aadf3dab3`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/results.rs`, lines 373, 387, 552, 630.
- **Old catalog scope**. Blob `8853644f5de800cdb96f09344e72252abacb5b69`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/lifecycle.rs`, lines 36, 51, 72, 91, 101.
- **DB Adapter RO factory**. Blob `8978d2c1be22d7f990bb3c302f9ebf198a17d803`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_ADAPTER/read.py`, lines 60, 81.
- **DB Adapter RW factory**. Blob `ca1fe6c3bd51d43bc9b9e81aa850361b614bfa53`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_ADAPTER/write.py`, lines 48, 67.
- **Reuse Python catalog translation**. Blob `951c1d8a5e9269e48f47cf43463d8fe59a05cd50`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_ADAPTER/_catalog.py`, lines 10, 36, 80.
- **Existing closed copy launch**. Blob `8af15d08c9bf0f2751b0a4ee20fdee522fb22382`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/_query_generation_launch.py`, lines 39, 93, 237.
- **Atom Lifecycle Tool adapter**. Blob `841e8ff0f28b3456e60cf273bb7d7b74f5cea466`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/atom_lifecycle_tools__shared.py`, lines 70, 114, 288, 332.
- **Tool uses admitted catalog**. Blob `add7a7ce7e5c18b3729586de7c78faef9b3d3bc7`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/project_database.py`, lines 12, 32.
- **Create Update Atom**. Blob `85335ec2e176e603cce9813bab25832899d14124`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM/create_update_atom__pub.py`, lines 25.
- **Change Atom Status**. Blob `eeda0747ecb61374395154fd5aa0cfb4866f46b1`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS/change_atom_status__pub.py`, lines 31.
- **One watcher source to reuse**. Blob `fecb28a22d362d6598a2d9dae96db04ccee22faf`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/rust_events.py`, lines 128, 267.
- **ANECHOIC capture path**. Blob `22a140888a7faf4f9482e490e2d8374cbe13aa06`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/sources/capture/native_capture_batch.py`, lines 72.
- **Implementation capture and Rust provider**. Blob `15497b6a8b739a0d8e28c18066c9ec30f653da8e`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/SOURCE_CAPTURE__shared.py`, lines 274, 344.
- **Reuse Atom projection rules**. Blob `d2d38e2b0896086379a11e3aefc4328bd445de2b`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_services/native_projection/native_projection.py`, lines 39, 133, 147.
- **Reuse current startup coordination**. Blob `ff697fde627356e8e27de4e7534c4dc5b0497e77`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_runtime/native_query_startup.py`, lines 38.
- **Reuse Backend entry**. Blob `4019b634d3cb26a63830cb8b20504d5cac06ad83`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/backend_tool_api.py`, lines 178.
- **Reuse C116 binding**. Blob `b5a2a14bd4c446d70aa65cb676db3106e018998b`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_BACKEND_C116/shared_api.py`, lines 30.
- **Current registry Tool template**. Blob `8e9910eba89e9e1f3490cb7b5517605f79657f2b`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/query_templates.py`, lines 10.
- **Current registry release commands**. Blob `d761a37f63c5f2d1cd5a54d80960bf03648dcdf2`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/providers/registry_release_command_provider.py`, lines 9, 28.
- **Current named and Result-only rebuild**. Blob `5014c2a91fe460e0e56954881da20b1b4915b776`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_runtime/native_query_rebuild.py`, lines 89, 186.
- **Console Callers keep existing operations**. Blob `0b78e1633ba472752f4e0c88cd09c55d9a34d492`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_FRONTEND/src/lib/api.ts`, lines 98, 160, 163.

## e67880f9fbb8e7eec1224f7ccd206bc2080b1b41

- **Removed typed source upload and application publication**. Blob `5c3f391f483376f021b3085aa72e5516010badd8`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/typed_publication.rs`, lines 362, 471, 852.
- **Removed Atom publication**. Blob `00956ebd751e0b51db7968bf441df1870265afa5`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src/atom_capture.rs`, lines 30, 599.
- **Historical DB Kernel Contract Draft**. Blob `7c99c15b11ade3bc7130384ea541e563611257c2`. `_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5260@1-draft-SPEC-COMPONENT_CONTRACT--serve-one-project-database.md`, lines 1.

## 698ea3c426f85d4dae3f768d5c92b7683e22cf90

- **Current Programmatic Manifest**. Blob `1aedb6244f6b1dab15cadc4647f15e5217041e96`. `_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-3045-SPEC-COMPONENT_MANIFEST--declare-programmatic.md`, lines 3, 17, 20, 24, 37.
- **Current File Adapter Manifest**. Blob `23e4b1f8c2595c54df7e9dd509ac8afc47f532f3`. `_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/FEATURE_TOOLS_C16/01_TIER_1_ARCHITECTURE/AN-S-3069-SPEC-COMPONENT_MANIFEST--declare-adapters.md`, lines 3, 17, 20, 24, 35.
- **Ready C111 Solution**. Blob `3a3aae8b28298083f191efb62f82da4cc1c6a11f`. `_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/ARTIFACTS_LIFECYCLE_TOOLS_C110/ATOM_LIFECYCLE_TOOLS_C111/02_ready/AN-S-5254-DES-SOLUTION--perform-guarded-atom-lifecycle-changes.md`, lines 3, 17, 20, 24, 26.
- **Legacy CLI graph entry and retained helper**. Blob `fcc56567ff4834b471fcc3418cd431c42572aa74`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/import_graph__shared.py`, lines 5, 51.
- **Legacy MCP embedding compatibility probe**. Blob `e1f2ad6c74e5c1fa99bf654a8e723b824b356a22`. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_CODEX_EXTENSION/mcp_app_probe.py`, lines 8, 9.
