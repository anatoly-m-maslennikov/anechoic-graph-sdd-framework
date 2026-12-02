"""Engine source fixture for Local Release packaging tests."""


def write_engine_sources(root):
    _write_skill(root)
    _write_locked_environments(root)
    _write_package_inputs(root)
    return _write_runtime_entries(root)


def _write_skill(root):
    skill = (
        root / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_AGENTIC/FEATURE_SKILLS/ane"
    )
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("ane skill", encoding="utf-8")
    (skill / "references").mkdir()
    (skill / "references/details.md").write_text(
        "skill reference", encoding="utf-8"
    )


def _write_locked_environments(root):
    (root / "pyproject.toml").write_text(
        "[project]\nname = 'fixture'\n", encoding="utf-8"
    )
    (root / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    for child in (
        "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine",
        "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/release",
        "LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/setup",
    ):
        directory = root / child
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "pyproject.toml").write_text(
            "[project]\nname = 'fixture'\n", encoding="utf-8"
        )
        (directory / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    (root / "version.toml").write_text(
        '[framework]\nversion = "0.4.1"\n', encoding="utf-8"
    )


def _write_package_inputs(root):
    tools = (
        root / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
    )
    tools.mkdir(parents=True)
    (tools / "tests").mkdir()
    (tools / "tests/test_retired.py").write_text(
        "# package-excluded test\n", encoding="utf-8"
    )
    (tools / "fixtures").mkdir()
    (tools / "fixtures/input.json").write_text("{}\n", encoding="utf-8")
    (tools / "README.md").write_text(
        "package-excluded prose\n", encoding="utf-8"
    )
    (tools / "scope_declaration_test_support.py").write_text(
        "# package-excluded test helper\n", encoding="utf-8"
    )
    (tools / "scope_declaration_render.py").write_text(
        "# package-excluded test renderer\n", encoding="utf-8"
    )
    skill = tools / "retained/SKILL.md"
    skill.parent.mkdir()
    skill.write_text("retained implementation skill\n", encoding="utf-8")
    subject_builder = tools / "GENERATE_ENTITY_GRAPH/render_entity_tree.py"
    subject_builder.parent.mkdir()
    subject_builder.write_text(
        "# retained subject builder\n", encoding="utf-8"
    )
    prompt = (
        root / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_AGENTIC/"
        "FEATURE_PROMPTS/retired.py"
    )
    prompt.parent.mkdir(parents=True)
    prompt.write_text("# source-only prompt\n", encoding="utf-8")


def _write_runtime_entries(root):
    bootstrap = (
        root / "LAYER_4_ENGINE_STUDIO_C14/MCP_PATCHBAY_C21/FEATURE_MCP/"
        "docker/start_mcp.py"
    )
    bootstrap.parent.mkdir(parents=True)
    bootstrap.write_bytes(
        b"#!/usr/bin/env python3\n# package bootstrap fixture\n"
    )
    bootstrap.chmod(0o755)
    (bootstrap.parent / "runtime.py").write_text(
        "# runtime entrypoint fixture\n", encoding="utf-8"
    )
    backend = (
        root / "LAYER_4_ENGINE_STUDIO_C14/IWE_CONSOLE_C43/APP_IWE_CONSOLE/"
        "FEATURE_IWE_CONSOLE_BACKEND"
    )
    backend.mkdir(parents=True)
    (backend / "tool_providers.json").write_text(
        '{"mcp_blacklist":[],"providers":[]}\n', encoding="utf-8"
    )
    return bootstrap
