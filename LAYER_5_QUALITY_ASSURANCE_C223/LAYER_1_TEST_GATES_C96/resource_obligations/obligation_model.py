"""Declare the operations that acquire and discharge an obligation."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Declaration(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class CallSite(_Declaration):
    unit: str = Field(min_length=1)
    call: str = Field(min_length=1)
    argument_prefix: str | None = None


class Operation(CallSite):
    action: Literal["acquire", "release", "transfer", "preserve"]
    may_raise: bool = True
    owner: str | None = None

    @model_validator(mode="after")
    def transfer_names_an_owner(self):
        if (self.action == "transfer") != bool(self.owner):
            raise ValueError("a transfer must name the receiving owner")
        return self


class Dispatch(CallSite):
    target: str = Field(min_length=1)


class Context(_Declaration):
    unit: str = Field(min_length=1)
    expression: str = Field(min_length=1)
    releases: bool = False
    may_raise: bool = False


class Obligation(_Declaration):
    name: str = Field(min_length=1)
    sources: list[str] = Field(min_length=1)
    entry: str = Field(min_length=1)
    operations: list[Operation] = Field(min_length=1)
    dispatch: list[Dispatch] = Field(default_factory=list)
    contexts: list[Context] = Field(default_factory=list)

    @model_validator(mode="after")
    def require_acquisition(self):
        if not any(
            operation.action == "acquire" for operation in self.operations
        ):
            raise ValueError("an obligation requires an acquire operation")
        return self
