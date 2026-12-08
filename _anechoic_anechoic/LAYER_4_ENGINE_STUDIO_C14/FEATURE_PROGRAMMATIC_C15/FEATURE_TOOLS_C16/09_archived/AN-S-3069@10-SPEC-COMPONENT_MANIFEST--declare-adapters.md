---
atom_family: SPEC
atom_id: AN-S-3069
container:
  component: C16
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 10
  updated_at: "2026-11-22T03:15:20.708033+00:00"
---

## Summary

Declare ADAPTERS

## Purpose

Provide guarded filesystem access, carrier I/O, and Journal storage.

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C30',
        name='ADAPTERS',
        viewpoint_whitelist=['SWD'],
        boundaries={
            'state': 'local',
            'code': {
                'imports': {'only': []},
                'exports': {
                    'code_access_rules__pub.module_visibility': 'public',
                    'code_access_rules__pub.parse_code_access': 'public',
                    'component_manifest__pub.parse_component_manifest': 'public',
                    'component_manifest__pub.parse_component_manifest_fields': 'public',
                    'formal_claim__pub.formal_claim': 'public',
                    'formal_claim__pub.iter_formal_claims': 'public',
                    'model_catalog__pub.bindings_from_workbench_rows': 'public',
                    'model_catalog__pub.class_bindings': 'public',
                    'native_model_claim__pub.NativeModelClaimError': 'public',
                    'native_model_claim__pub.parse_native_model_claim': 'public',
                    'native_model_claim__pub.validate_aspect_hierarchy': 'public',
                    'native_model_claim__pub.validate_aspect_instance': 'public',
                    'package_spec__pub.read_package_spec': 'public',
                    'realization_ownership__pub.CodeAccessOwnership': 'public',
                    'realization_ownership__pub.build_code_access_ownership': 'public',
                    'scope_declaration_parse__pub.ScopeUnitDeclaration': 'public',
                    'scope_declaration_parse__pub.ScopeUnitDeclarations': 'public',
                    'scope_declaration_parse__pub.parse_scope_unit_declaration': 'public',
                    'scope_unit_declarations__pub.ScopeUnitDeclarations': 'public',
                    'scope_unit_declarations__pub.read_scope_unit_declarations': 'public',
                    'carrier_compat__pub.is_current_requirement_declaration': 'public',
                    'carrier_compat__pub.matches_carrier_label': 'public',
                    'legacy_relation__pub.emits_instance_inverse': 'public',
                    'model_class_subject__pub.model_class_target': 'public',
                    'python_claim__pub.PythonModelClaimError': 'public',
                    'python_claim__pub.parse_grouped_python_model_claim': 'public',
                    'python_claim__pub.parse_python_model_claim': 'public',
                    'python_claim__pub.parse_structured_python_model_claim': 'public',
                    'settings_context__pub.ProjectSettingsValueError': 'public',
                    'settings_context__pub.bind_settings_selection': {'private': ['C16']},
                    'settings_context__pub.bound_selection': {'private': ['C16']},
                    'settings_context__pub.control_root': 'public',
                    'settings_context__pub.project_identity': 'public',
                    'settings_context__pub.project_identity_prefix': 'public',
                    'component_contract__pub.read_component_contract': 'public',
                    'scope_carrier__pub.DELEGATION_ROLE_FOLDERS': 'public',
                    'scope_carrier__pub.ScopeDeclarationError': 'public',
                    'scope_carrier__pub.has_projection_marker': 'public',
                    'scope_carrier__pub.has_scope_declaration_form': 'public',
                    'scope_carrier__pub.read_scope_carrier': 'public',
                    'subject_notation__pub': 'public',
                    'subject_notation__pub.Name': 'public',
                    'subject_notation__pub.Path': 'public',
                    'subject_notation__pub.Qualification': 'public',
                    'subject_notation__pub.RelationChain': 'public',
                    'subject_notation__pub.SelectionGroup': 'public',
                    'subject_notation__pub.SelectionSuffix': 'public',
                    'subject_notation__pub.SubjectNotationError': 'public',
                    'subject_notation__pub.get_profile': 'public',
                    'subject_notation__pub.namespace_local_expression': 'public',
                    'subject_notation__pub.parse_subject_expression': 'public',
                    'subject_notation__pub.render_subject': 'public',
                    'carrier_compat__pub.StatusModelError': 'public',
                    'carrier_compat__pub.canonical_status': 'public',
                    'carrier_compat__pub.is_logical_container': 'public',
                    'carrier_compat__pub.project_root_container_view': 'public',
                    'carrier_layout__pub.PlacementError': 'public',
                    'carrier_layout__pub.admitted_parent': 'public',
                    'carrier_layout__pub.carrier_slug': 'public',
                    'carrier_layout__pub.compile_role_folders': 'public',
                    'carrier_layout__pub.derive_filename': 'public',
                    'carrier_layout__pub.role_folders_from_orders': 'public',
                    'carrier_read__pub.CarrierError': 'public',
                    'carrier_read__pub.ParsedCarrier': 'public',
                    'carrier_read__pub.parse_carrier': 'public',
                    'native_carrier_header__pub.canonical_native_header': 'public',
                    'native_carrier_header__pub.native_header_model_fields': 'public',
                    'native_carrier_header__pub.native_header_view': 'public',
                    'native_carrier_placement__pub.ARCHIVE_DIRECTORY': 'public',
                    'native_carrier_placement__pub.COMPLETE_DIRECTORY': 'public',
                    'native_carrier_placement__pub.CUSTOM_MODEL_DIRECTORY': 'public',
                    'native_carrier_placement__pub.DRAFT_DIRECTORY': 'public',
                    'native_carrier_placement__pub.PROJECT_CONFIG_DIRECTORY': 'public',
                    'native_carrier_placement__pub.READY_DIRECTORY': 'public',
                    'native_carrier_placement__pub.TICKET_DIRECTORY': 'public',
                    'native_carrier_placement__pub.native_carrier_path': 'public',
                    'native_carrier_placement__pub.native_ticket_asset': 'public',
                    'native_carrier_placement__pub.native_ticket_label': 'public',
                    'native_carrier_placement__pub.spec_viewpoint_directories': 'public',
                    'atom_reference__pub.atom_identifier': 'public',
                    'atom_reference__pub.derive_atom_ref': 'public',
                    'carrier_compat__pub.GROUP_FIELDS': 'public',
                    'carrier_compat__pub.GROUP_ORDER': 'public',
                    'carrier_compat__pub.ROLE_FIELDS': 'public',
                    'carrier_compat__pub.canonical_role_name': 'public',
                    'carrier_compat__pub.carrier_read_view': 'public',
                    'carrier_compat__pub.carrier_status_folder': 'public',
                    'carrier_compat__pub.equal_values': 'public',
                    'carrier_compat__pub.header_field_paths': 'public',
                    'carrier_compat__pub.header_path': 'public',
                    'carrier_compat__pub.header_value': 'public',
                    'carrier_compat__pub.matches_named_value': 'public',
                    'carrier_compat__pub.named_value_token': 'public',
                    'carrier_compat__pub.path_value': 'public',
                    'ADAPTERS_C30__pub.CEILINGS': 'public',
                    'ADAPTERS_C30__pub.LimitReached': 'public',
                    'ADAPTERS_C30__pub.ReadContext': 'public',
                    'ADAPTERS_C30__pub.ReadFailure': 'public',
                    'ADAPTERS_C30__pub.open_regular': 'public',
                    'ADAPTERS_C30__pub.protected': 'public',
                    'ADAPTERS_C30__pub.TemporaryBoundaryError': 'public',
                    'ADAPTERS_C30__pub.validate_directory_components': 'public',
                    'settings_carrier__pub.parse_settings_carrier': 'public',
                    'settings_carrier__pub.read_settings_carrier': 'public',
                    'settings_carrier__pub.write_settings_carrier': 'public',
                    'carrier_syntax__pub.CarrierError': 'public',
                    'carrier_syntax__pub.UniqueSafeLoader': 'public',
                    'carrier_syntax__pub.check_yaml_resources': 'public',
                    'carrier_syntax__pub.parse_carrier_syntax': 'public',
                    'journal_settings__pub.configured_journal_root': 'public',
                    'journal_settings__pub.journal_storage': 'public',
                    'journal_settings__pub.validated_journal_root': 'public',
                    'work_journal__pub.MAX_DATABASE_EVENT_BYTES': 'public',
                    'work_journal__pub.PROJECT_DATABASE': 'public',
                    'work_journal__pub.append_sealed_events': 'public',
                    'work_journal__pub.canonical_json_bytes': 'public',
                    'work_journal__pub.journal_inbox': 'public',
                    'work_journal__pub.pending_database_journal': 'public',
                },
            },
        },
    ),
)
```
