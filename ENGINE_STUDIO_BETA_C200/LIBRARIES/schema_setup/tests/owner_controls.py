"""Reject altered owner rosters even when the supplied pin matches their bytes."""

from dataclasses import replace
from pathlib import Path

from ..declarations import owner_catalog


def redirected(row):
    return replace(row, sql=row.sql.replace(row.name, "canon.mrt_model", 1))


def main():
    atoms = (
        Path(__file__).resolve().parents[4]
        / "_anechoic_anechoic"
        / ("ENGINE_STUDIO_BETA_C200")
    )
    loader = owner_catalog(atoms, "C211")
    projector = owner_catalog(atoms, "C217")
    first, second, third = loader.declarations
    cases = (
        ("duplicate", replace(loader, declarations=(first, second, first))),
        (
            "mixed_catalog",
            replace(
                loader, declarations=(first, second, projector.declarations[0])
            ),
        ),
        (
            "foreign_declaration",
            replace(
                loader,
                declarations=(first, second, replace(third, owner="C217")),
            ),
        ),
        (
            "different_create_target",
            replace(loader, declarations=(first, second, redirected(third))),
        ),
    )
    for name, catalog in cases:
        try:
            catalog.verify(catalog.basis)
        except ValueError:
            print(f"PASS {name}")
        else:
            raise AssertionError(f"Admitted {name}")


if __name__ == "__main__":
    main()
