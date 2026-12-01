"""Focused Workbench HTTP contract cases."""


class NativeWorkbenchLifecycleCases:
    async def _lifecycle_gateway(self, selection):
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
            native_runtime_gateway,
        )

        gateway = self.enterContext(native_runtime_gateway(selection))
        await gateway.initialize()
        self.addAsyncCleanup(gateway.close)
        return gateway

    async def test_manifest_change_blocks_lifecycle_until_gateway_restarts(
        self,
    ):
        from ..group_3 import test_native_workbench_http as _test_module
        from ....FEATURE_MCP__tests__shared import project

        root = self.root / "lifecycle"
        root.mkdir()
        selection = project(root)
        gateway = await self._lifecycle_gateway(selection)
        manifest = selection.manifest_path
        atom_id, version = selection.manifest_ref.split("@")
        next_version = int(version) + 1
        manifest.write_text(
            manifest.read_text().replace(
                f"version: {version}\n", f"version: {next_version}\n", 1
            )
        )
        request = _test_module.types.CallToolRequestParams(
            name="atom_lifecycle_create_update_atom",
            arguments={
                "header": {
                    "atom_family": "TKT",
                    "container": {"component": "C00"},
                    "context": {"template": "task"},
                },
                "summary": "Manifest reload regression",
            },
        )
        result = await gateway.call(None, request)
        self.assertTrue(result.is_error, result.structured_content)
        value = result.structured_content
        self.assertTrue(
            any(
                diagnostic.startswith("project_manifest_reload_required")
                for diagnostic in value.get("diagnostics", [])
            ),
            value,
        )
        self.assertFalse(value.get("source"))
        self.assertFalse(value.get("publication"))
        await gateway.close()

        fresh = await self._lifecycle_gateway(
            _test_module.startup_selection(root)
        )
        self.assertEqual(
            f"{atom_id}@{next_version}", fresh.selection.manifest_ref
        )
        result = await fresh.call(None, request)
        self.assertFalse(result.is_error, result.structured_content)
        self.assertTrue(
            (root / result.structured_content["source"]["path"]).is_file()
        )

    async def test_lifecycle_catalog_and_saved_references(self):
        from ....FEATURE_MCP__tests__shared import project

        self.lifecycle_root = self.root / "lifecycle"
        self.lifecycle_root.mkdir()
        gateway = await self._lifecycle_gateway(project(self.lifecycle_root))
        tools = {tool.name: tool for tool in gateway.tools}
        lifecycle = {
            name for name in tools if name.startswith("atom_lifecycle_")
        }
        self.assertEqual(
            {
                "atom_lifecycle_create_update_atom",
                "atom_lifecycle_change_atom_status",
            },
            lifecycle,
        )
        self.assertEqual(
            {
                "atom_id",
                "copy",
                "edit",
                "expected_updated_at",
                "header",
                "summary",
                "content",
                "remove_relations",
            },
            set(
                tools["atom_lifecycle_create_update_atom"].input_schema[
                    "properties"
                ]
            ),
        )

        draft = await self._create_lifecycle_examples(gateway)
        await self._promote_and_revise(gateway, draft)

    async def _create_lifecycle_examples(self, gateway):
        await self._call_lifecycle(
            gateway,
            "atom_lifecycle_create_update_atom",
            {
                "header": {
                    "atom_family": "TKT",
                    "container": {"component": "C00"},
                    "context": {"template": "spec_proposal"},
                    "priority": 2,
                },
                "content": "## Summary\n\nExample proposal.\n",
            },
            "completed",
            "source",
        )
        draft = await self._call_lifecycle(
            gateway,
            "atom_lifecycle_create_update_atom",
            {
                "header": {
                    "atom_family": "TKT",
                    "container": {"component": "C00"},
                    "context": {"template": "task", "label": "Task"},
                    "priority": 2,
                },
                "content": "## Summary\n\nLifecycle catalog check.\n",
            },
            "completed",
            "source",
        )
        return draft

    async def _promote_and_revise(self, gateway, draft):
        current = await self._call_lifecycle(
            gateway,
            "atom_lifecycle_change_atom_status",
            {
                "atom_id": draft["ref_id"],
                "target_status": "active",
            },
            "completed",
            "source",
        )
        self.assertEqual(draft["atom_id"], current["atom_id"])
        revision = await self._call_lifecycle(
            gateway,
            "atom_lifecycle_create_update_atom",
            {
                "atom_id": current["ref_id"],
                "content": (
                    "## Summary\n\nLifecycle catalog check.\n\nRevised.\n"
                ),
            },
            "completed",
            "source",
        )
        self.assertEqual(draft["atom_id"], revision["atom_id"])
        self.assertEqual(current["version"] + 1, revision["version"])
        self.assertEqual(
            f"{revision['atom_id']}@{revision['version']}-draft",
            revision["ref_id"],
        )

    async def _call_lifecycle(self, gateway, name, arguments, status, field):
        from ..group_3 import test_native_workbench_http as _test_module

        response = await gateway.call(
            None,
            _test_module.types.CallToolRequestParams(
                name=name, arguments=arguments
            ),
        )
        self.assertFalse(response.is_error, response.structured_content)
        value = response.structured_content
        self.assertEqual(status, value["status"], value)
        saved = value[field].get("saved", value[field])
        self.assertTrue((self.lifecycle_root / saved["path"]).is_file(), saved)
        self.assertTrue(
            _test_module.Path(saved["path"]).name.startswith(
                (
                    saved["ref_id"]
                    if saved["status"] == "draft"
                    else saved["atom_id"]
                )
                + "-"
            ),
            saved,
        )
        return saved

    async def test_generated_lifecycle_catalog_is_public(self):
        from ..group_3 import test_native_workbench_http as _test_module

        mcp = _test_module.Path(_test_module.__file__).resolve().parents[4]
        _test_module.sys.path.insert(0, str(mcp / "docker"))
        self.addCleanup(_test_module.sys.path.remove, str(mcp / "docker"))
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.image.image__shared import (
            compile_tool_registry,
        )

        registry = _test_module.json.loads(
            await _test_module.asyncio.to_thread(
                compile_tool_registry,
                mcp.parents[3],
                timeout=60,
                max_output=2_000_000,
            )
        )
        provider = next(
            item
            for item in registry["providers"]
            if item["provider_id"] == "lifecycle"
        )
        self.assertEqual("tool_descriptors", provider["descriptor_factory"])
        expected = {
            "atom_lifecycle_create_update_atom",
            "atom_lifecycle_change_atom_status",
        }
        self.assertEqual(
            expected, {tool["name"] for tool in provider["tools"]}
        )
        self.assertTrue(expected <= set(registry["public_tools"]))
        self.assertFalse(expected & set(registry["mcp_blacklist"]))
        create = next(
            tool
            for tool in provider["tools"]
            if tool["name"] == "atom_lifecycle_create_update_atom"
        )
        self.assertEqual(
            {
                "atom_id",
                "copy",
                "edit",
                "expected_updated_at",
                "header",
                "summary",
                "content",
                "remove_relations",
            },
            set(create["inputSchema"]["properties"]),
        )
