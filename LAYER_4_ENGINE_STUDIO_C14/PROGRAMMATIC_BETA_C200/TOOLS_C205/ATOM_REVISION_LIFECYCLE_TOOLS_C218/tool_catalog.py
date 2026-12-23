"""Stage 1 metadata for the two admitted Decision lifecycle tools."""

from .decision_requests import CHANGE_STATUS, CREATE_UPDATE


def tool_catalog():
    return [
        {'name': CREATE_UPDATE, 'description': 'Create a Decision Draft or edit an exact Decision Draft.',
         'inputSchema': {'type': 'object', 'additionalProperties': False, 'properties': {
             'atom_id': {'type': ['string', 'null']}, 'copy': {'const': False}, 'edit': {'type': 'boolean'},
             'expected_updated_at': {'type': ['string', 'null']}, 'remove_relations': {'type': 'null'},
             'header': {'type': ['object', 'null']}, 'summary': {'type': ['string', 'null']},
             'content': {'type': ['string', 'null']}}}},
        {'name': CHANGE_STATUS, 'description': 'Move one Decision Draft to Ready.',
         'inputSchema': {'type': 'object', 'additionalProperties': False,
                         'required': ['atom_id', 'version', 'target_status'], 'properties': {
                             'atom_id': {'type': 'string'}, 'version': {'type': 'integer', 'minimum': 1},
                             'target_status': {'const': 'ready'}}}},
    ]
