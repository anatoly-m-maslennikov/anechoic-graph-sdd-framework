from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (
    formal_claim_fences,
)

from ..LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_2_SPEC_READING_C83.\
    SPECIFICATION_MODEL_C85._package__shared \
    import normalize_workflow, parse_workflow  # fmt: skip
from ..LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_3_MERMAID_RENDERER_C87.\
    _package__shared \
    import render_workflow_diagram  # fmt: skip


def compile_workflow(config):
    model = normalize_workflow(config)
    return {"model": model, "mermaid": render_workflow_diagram(model)}


def prepare_workflow(source, action):
    if not isinstance(source, str) or (
        action is not None and not isinstance(action, str)
    ):
        raise ValueError("Expected Solution source and an optional action")
    fences = list(formal_claim_fences(source))
    if not fences or any(language != "python" for language, _ in fences):
        raise ValueError("Expected Python workflow Formal Claims")
    workflows = [parse_workflow(code) for _, code in fences]
    if len({workflow["component"] for workflow in workflows}) != 1:
        raise ValueError("Solution workflows must belong to one Component")
    by_action = {workflow["action"]: workflow for workflow in workflows}
    if len(by_action) != len(workflows):
        raise ValueError("Duplicate Solution action")
    if action is None:
        if len(workflows) != 1:
            raise ValueError(
                "Specify --action for a Solution with multiple workflows"
            )
        action = workflows[0]["action"]
    if action not in by_action:
        raise ValueError(f"Unknown Solution action: {action}")
    workflow = by_action[action]
    return {
        "workflow": workflow,
        "compiled": compile_workflow(workflow["machine"]),
    }
