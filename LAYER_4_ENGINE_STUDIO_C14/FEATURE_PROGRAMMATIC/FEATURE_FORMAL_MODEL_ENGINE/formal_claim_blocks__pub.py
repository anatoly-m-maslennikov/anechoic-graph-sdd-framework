"""Compile Python Formal Claim fences into model statements."""

from __future__ import annotations

import json
import sys

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (
    formal_claim_fences,
)


def formal_claim_blocks(
    body: str, *, model_class_bindings=None, skip_typed_model_properties=False
) -> tuple[str, ...]:
    """Read model fences at Claim/Formal Claim in the compiler's statement format."""
    blocks: list[str] = []
    for language, text in formal_claim_fences(body):
        if language != "python":
            continue
        from FEATURE_PROGRAMMATIC.FEATURE_FORMAL_MODEL_ENGINE.\
            legacy_claim_compiler__pub \
            import compile_python_model_claim  # fmt: skip

        if skip_typed_model_properties:
            from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.claims.claims__shared import (
                parse_native_model_claim,
            )

            declaration = parse_native_model_claim(text)
            if (
                declaration
                and declaration.get("model_value_format")
                and declaration.get("arguments", {}).get("relation_name")
                == "IS_PROPERTY_OF"
            ):
                continue
        blocks.append(
            ";\n".join(
                compile_python_model_claim(
                    text, model_class_bindings=model_class_bindings
                )
            )
        )
    return tuple(blocks)


def main():
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line)
            if (
                not isinstance(request, dict)
                or set(request) != {"body", "bindings"}
                or not isinstance(request["body"], str)
                or (
                    request["bindings"] is not None
                    and not isinstance(request["bindings"], dict)
                )
            ):
                raise ValueError("Invalid Formal Claim compiler request")
            reply = {
                "blocks": formal_claim_blocks(
                    request["body"], model_class_bindings=request["bindings"]
                )
            }
        except (ValueError, TypeError, KeyError) as error:
            reply = {"error": str(error)}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
