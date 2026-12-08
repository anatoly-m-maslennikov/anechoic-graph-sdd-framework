"""Declarations for Python encapsulation checks."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Declaration(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class OwnedValue(_Declaration):
    unit: str
    expression: str
    kind: Literal["state", "capability"]
    mutable_children: bool = False
    capability_operations: list[str] = Field(default_factory=list)
    external_calls: list[str] = Field(default_factory=list)
    shallow_copies: list[str] = Field(default_factory=list)
    independent_copies: list[str] = Field(default_factory=list)


class ExtensionPoints(_Declaration):
    base: str
    hooks: list[str]


class ProtectedCallbacks(_Declaration):
    unit: str
    contexts: list[str] = Field(min_length=1)
    callbacks: list[str] = Field(min_length=1)


class ReadOnlyInput(_Declaration):
    unit: str
    parameter: str


class InputCall(_Declaration):
    unit: str
    call: str


class InputDispatch(InputCall):
    target: str


class EncapsulationContract(_Declaration):
    name: str
    sources: list[str] = Field(min_length=1)
    exports: list[str] = Field(default_factory=list)
    exposed_types: list[str] = Field(default_factory=list)
    owned_values: list[OwnedValue] = Field(default_factory=list)
    extensions: list[ExtensionPoints] = Field(default_factory=list)
    protected_callbacks: list[ProtectedCallbacks] = Field(default_factory=list)
    read_only_inputs: list[ReadOnlyInput] = Field(default_factory=list)
    input_readers: list[InputCall] = Field(default_factory=list)
    input_mutators: list[InputCall] = Field(default_factory=list)
    input_dispatch: list[InputDispatch] = Field(default_factory=list)

    @model_validator(mode="after")
    def require_rule(self):
        if not any(
            (
                self.exports,
                self.owned_values,
                self.extensions,
                self.protected_callbacks,
                self.read_only_inputs,
            )
        ):
            raise ValueError("declare at least one encapsulation check")
        return self
