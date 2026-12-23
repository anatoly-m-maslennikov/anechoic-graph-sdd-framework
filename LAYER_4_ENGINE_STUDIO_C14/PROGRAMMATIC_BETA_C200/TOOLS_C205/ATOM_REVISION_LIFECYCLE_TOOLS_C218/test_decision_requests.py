"""Stage 1 request admission checks; no file effects or routing fixtures."""

import unittest

from .decision_requests import (
    CHANGE_STATUS,
    CREATE_UPDATE,
    CreateDecision,
    EditDecision,
    ReadyDecision,
    parse_request,
)

CREATE = {
    'header': {'atom_family': 'SPEC', 'container': {'component': 'C14'}, 'tier': 1,
               'context': {'template': 'decision', 'viewpoint': 'SPEC'}},
    'summary': 'A Decision',
    'content': '## Decision\n\nUse the resolver\n\n## Details\n\nFixture details\n',
}
EDIT = {'atom_id': 'AN-S-9002@1-draft', 'edit': True, 'expected_updated_at': 'confirmed-marker',
        'summary': 'An edited Decision'}
READY = {'atom_id': 'AN-S-9002', 'version': 1, 'target_status': 'ready'}


class DecisionRequests(unittest.TestCase):
    def test_create_edit_and_ready(self):
        self.assertEqual(parse_request(CREATE_UPDATE, CREATE),
                         CreateDecision('C14', 1, 'SPEC', 'A Decision', CREATE['content']))
        self.assertEqual(parse_request(CREATE_UPDATE, EDIT),
                         EditDecision('AN-S-9002', 1, 'confirmed-marker', 'An edited Decision', None))
        self.assertEqual(parse_request(CHANGE_STATUS, READY), ReadyDecision('AN-S-9002', 1))

    def test_reject_outside_slice(self):
        header = CREATE['header']
        controls = (
            (CREATE_UPDATE, {**CREATE, 'copy': True}),
            (CREATE_UPDATE, {**CREATE, 'atom_id': 'AN-S-9002'}),
            (CREATE_UPDATE, {**CREATE, 'header': {**header, 'context': {'template': 'solution', 'viewpoint': 'SPEC'}}}),
            (CREATE_UPDATE, {**CREATE, 'header': {**header, 'container': {'component': '../C14'}}}),
            (CREATE_UPDATE, {**CREATE, 'project_root': '/caller-supplied'}),
            (CREATE_UPDATE, {**EDIT, 'atom_id': 'AN-S-9002@1'}),
            (CREATE_UPDATE, {**EDIT, 'expected_updated_at': None}),
            (CREATE_UPDATE, {**EDIT, 'header': header}),
            (CHANGE_STATUS, {**READY, 'target_status': 'active'}),
            (CHANGE_STATUS, {**READY, 'atom_id': 'AN-S-9002@1-draft'}),
            (CHANGE_STATUS, {**READY, 'version': None}),
            (CHANGE_STATUS, {**READY, 'version': True}),
            (CHANGE_STATUS, {**READY, 'version': 1 << 64}),
        )
        for tool, request in controls:
            with self.subTest(tool=tool, request=request), self.assertRaises(ValueError):
                parse_request(tool, request)
