"""Stage 1 request admission checks; no file effects or routing fixtures."""

import unittest

from .decision_requests import (
    CHANGE_STATUS,
    CREATE_UPDATE,
    CreateDraft,
    DeriveDraft,
    EditDraft,
    ReadyDraft,
    parse_request,
)

CREATE = {
    "header": {
        "atom_family": "SPEC",
        "container": {"component": "C14"},
        "tier": 1,
        "context": {"template": "decision", "viewpoint": "SPEC"},
    },
    "summary": "A Decision",
    "content": "## Decision\n\nUse the resolver\n\n## Details\n\nFixture details\n",
}
EDIT = {
    "atom_id": "AN-S-9002@1-draft",
    "edit": True,
    "expected_updated_at": "confirmed-marker",
    "summary": "An edited Decision",
}
READY = {"atom_id": "AN-S-9002", "version": 1, "target_status": "ready"}


class DecisionRequests(unittest.TestCase):
    def test_create_edit_and_ready(self):
        self.assertEqual(
            parse_request(CREATE_UPDATE, CREATE),
            CreateDraft(
                "C14", 1, "SPEC", "decision", "A Decision", CREATE["content"]
            ),
        )
        self.assertEqual(
            parse_request(CREATE_UPDATE, EDIT),
            EditDraft(
                "AN-S-9002", 1, "confirmed-marker", "An edited Decision", None
            ),
        )
        self.assertEqual(
            parse_request(CHANGE_STATUS, READY), ReadyDraft("AN-S-9002", 1)
        )

    def test_template_resolution_is_not_a_wire_allowlist(self):
        header = {
            **CREATE["header"],
            "context": {"template": "project_axiom", "viewpoint": "SPEC"},
        }
        request = parse_request(CREATE_UPDATE, {**CREATE, "header": header})
        self.assertIsInstance(request, CreateDraft)
        assert isinstance(request, CreateDraft)
        self.assertEqual(request.template, "project_axiom")

    def test_derive_matches_existing_source_selectors(self):
        for selector, version, status, copy in (
            ("AN-S-9002", None, "active", False),
            ("AN-S-9002@3", 3, None, False),
            ("AN-S-9002@2-draft", 2, "draft", True),
        ):
            self.assertEqual(
                parse_request(
                    CREATE_UPDATE, {"atom_id": selector, "copy": copy}
                ),
                DeriveDraft("AN-S-9002", version, status, copy, None, None),
            )

    def test_reject_outside_slice(self):
        header = CREATE["header"]
        controls = (
            (CREATE_UPDATE, {**CREATE, "copy": True}),
            (CREATE_UPDATE, {**CREATE, "atom_id": "AN-S-9002"}),
            (
                CREATE_UPDATE,
                {
                    **CREATE,
                    "header": {
                        **header,
                        "context": {"template": "", "viewpoint": "SPEC"},
                    },
                },
            ),
            (
                CREATE_UPDATE,
                {
                    **CREATE,
                    "header": {**header, "container": {"component": "../C14"}},
                },
            ),
            (CREATE_UPDATE, {**CREATE, "project_root": "/caller-supplied"}),
            (CREATE_UPDATE, {**EDIT, "atom_id": "AN-S-9002@1"}),
            (CREATE_UPDATE, {**EDIT, "expected_updated_at": None}),
            (CREATE_UPDATE, {**EDIT, "header": header}),
            (CHANGE_STATUS, {**READY, "target_status": "active"}),
            (CHANGE_STATUS, {**READY, "atom_id": "AN-S-9002@1-draft"}),
            (CHANGE_STATUS, {**READY, "version": None}),
            (CHANGE_STATUS, {**READY, "version": True}),
            (CHANGE_STATUS, {**READY, "version": 1 << 64}),
        )
        for tool, request in controls:
            with (
                self.subTest(tool=tool, request=request),
                self.assertRaises(ValueError),
            ):
                parse_request(tool, request)
