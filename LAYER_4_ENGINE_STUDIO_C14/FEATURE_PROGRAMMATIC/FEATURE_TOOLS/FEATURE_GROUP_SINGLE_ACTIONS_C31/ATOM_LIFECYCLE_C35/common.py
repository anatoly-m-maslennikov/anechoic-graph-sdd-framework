"""Validation error for typed Atom declarations."""


class InputError(ValueError):
    def __init__(self, field, message, *, format=None, allowed_values=None):
        super().__init__(message)
        self.field = field
        self.detail = {"error": message}
        if allowed_values is not None:
            self.detail["allowed_values"] = sorted(allowed_values)
        if format is not None or allowed_values is None:
            self.detail["format"] = format or "valid value"
        self.requested_input = {field: self.detail}

    @classmethod
    def combine(cls, errors):
        first = errors[0]
        first.requested_input = {
            field: detail
            for error in errors
            for field, detail in error.requested_input.items()
        }
        return first
