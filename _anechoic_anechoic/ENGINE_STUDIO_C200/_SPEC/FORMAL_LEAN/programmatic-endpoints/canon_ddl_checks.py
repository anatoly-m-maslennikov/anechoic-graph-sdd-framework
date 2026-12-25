"""Emit Lean guards that bind the proposed Canon roster to the Active DDL Atoms."""

from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'policy-library'))
from studio_atoms import by_id

ROSTERS = (
    (213, 'model', [5884, 5885, 5905, 5906, 5907]),
    (214, 'structure', [5886, 5887, 5888, 5908, 5909, 5910]),
    (215, 'formalSpec', [5889, 5911, 5912, 5913]),
)


def selected_table(path, owner):
    text = path.read_text(encoding='utf-8')
    header = text.split('---\n', 2)[1]
    declared = re.search(r'^container:\n  component: (C\d+)$', header, re.M)
    identity = re.search(r'SchemaIdentity := ⟨"(C\d+)", "(canon\.[a-z_]+)"⟩', text)
    target = re.search(r'^CREATE TABLE IF NOT EXISTS (canon\.[a-z_]+) \($', text, re.M)
    if (not declared or not identity or not target or declared[1] != f'C{owner}'
            or identity.groups() != (f'C{owner}', target[1]) or '\n  status: active\n' not in header):
        raise ValueError(f'{path}: compilation requires an Active, exact-owner table declaration')
    return target[1]


def main():
    project = Path(sys.argv[1])
    numbers = [number for _, _, roster in ROSTERS for number in roster]
    paths = dict(zip(numbers, by_id(project, [f'AN-S-{number}' for number in numbers]), strict=True))
    print('import CanonOwnedTables\nopen Anechoic.Programmatic.Endpoint.CanonOwnedTables')
    for owner, name, atom_ids in ROSTERS:
        tables = [selected_table(paths[number], owner) for number in atom_ids]
        print(f'#guard (Builder.{name}).tables == {json.dumps(tables)}')


if __name__ == '__main__':
    main()
