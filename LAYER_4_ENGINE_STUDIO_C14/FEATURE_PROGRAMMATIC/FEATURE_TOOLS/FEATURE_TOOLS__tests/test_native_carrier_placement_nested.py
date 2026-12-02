import unittest

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import native_ticket_label  # fmt: skip

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests \
    .test_native_carrier_placement import (  # fmt: skip
    header, path,
)
# fmt: on


class NativeCarrierNestedPlacementTests(unittest.TestCase):
    def test_nested_labels_are_derived_from_direct_owner(self):
        for template, label, token in [
            ("task", "Subtask", "SUBTASK"),
            ("epic", "Sub-epic", "SUB_EPIC"),
        ]:
            with self.subTest(template=template):
                self.assertEqual(
                    native_ticket_label(template, template), label
                )
                h = header("TKT", template, container={"atom": "AN-T-4"})
                h["context"]["label"] = label
                self.assertEqual(
                    path(h, owner_template=template),
                    f"/project/unit/AN-T-1-{token}--a-useful-summary.md",
                )
        self.assertEqual("Task", native_ticket_label("task", "epic"))
        self.assertEqual("Task", native_ticket_label("task", "task", "Epic"))
        self.assertEqual(
            "Sub-epic", native_ticket_label("epic", "task", "Sub-epic")
        )
        self.assertEqual("Task", native_ticket_label("task", None))
        self.assertEqual(
            "Version", native_ticket_label("task", "task", label="Version")
        )
        self.assertIn(
            "-TASK--",
            path(
                header("TKT", "task", container={"atom": "AN-T-4"}),
                owner_template="task",
            ),
        )

    def test_atom_owned_nested_status_and_spec(self):
        container = {"atom": "AN-T-4"}
        owner = "/project/__TICKETS/TASKS/epic/task"
        for status, folder, marker in [
            ("backlog", "backlog", "AN-T-1"),
            ("draft", "01_draft", "AN-T-1@2-draft"),
            ("archived", "09_archived", "AN-T-1@2"),
        ]:
            with self.subTest(status=status):
                h = header("TKT", "task", status=status, container=container)
                self.assertEqual(
                    path(h, owner=owner, owner_template="task"),
                    f"{owner}/{folder}/{marker}-TASK--a-useful-summary.md",
                )
        self.assertEqual(
            path(header(lens="DES/DOM", container=container), owner=owner),
            f"{owner}/_DES/DOM/AN-S-1-DOM--a-useful-summary.md",
        )
        self.assertEqual(
            path(
                header(
                    "PROJECT_CONFIG",
                    "action",
                    status="draft",
                    container=container,
                ),
                owner=owner,
            ),
            f"{owner}/01_draft/AN-P-1@2-draft-ACTION--a-useful-summary.md",
        )

    def test_unsupported_inputs_fail(self):
        for summary in ["—", "résumé", ""]:
            with self.subTest(summary=summary), self.assertRaises(ValueError):
                path(header(), summary)
        with self.assertRaises(ValueError):
            path(header("TKT", "unknown"))
        self.assertEqual(
            path(header(container={"atom": "AN-S-2"})),
            "/project/unit/_SPEC/AN-S-1-SPEC--a-useful-summary.md",
        )
        self.assertEqual(
            path(header("PROJECT_CONFIG", status="draft")),
            "/project/__PROJECT_CONFIG/01_draft/AN-P-1@2-draft--a-useful-"
            "summary.md",
        )
