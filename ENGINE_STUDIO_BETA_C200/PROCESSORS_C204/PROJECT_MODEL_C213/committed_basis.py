"""Compare the C213 publication with the Model paired to a compiled validator."""


def verify_committed_basis(basis, document, models, templates):
    if (
        len(models) != 1
        or models[0]["basis"] != basis
        or models[0]["model"] != document
    ):
        raise ValueError("Committed Model does not match the paired validator")
    catalog = document["templates"]
    expected = {row["id"]: row for row in catalog}
    actual = {row["id"]: row["template"] for row in templates}
    if (
        len(expected) != len(catalog)
        or len(actual) != len(templates)
        or actual != expected
        or any(row["basis"] != basis for row in templates)
    ):
        raise ValueError(
            "Committed Templates do not match the paired validator"
        )
