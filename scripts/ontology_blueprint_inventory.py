#!/usr/bin/env python3
"""Report Beta Ontology Declarations and their referenced source revisions."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROL = ROOT / '_anechoic_anechoic'
ONTOLOGY = CONTROL / 'LAYER_1_ONTOLOGY_BLUEPRINT_C82'
BLUEPRINT = ONTOLOGY / 'LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222' / '_SPEC' / 'FORMAL_LEAN'
LEGACY_SOURCE_FOLDERS = {
    'CONTINUANT_PITCHFORK_C9': 'LAYER_1_CONTINUANT_PITCHFORK_C9',
    'OCCURRENT_METRONOME_C58': 'LAYER_2_OCCURRENT_METRONOME_C58',
}


def source_evidence(reference):
    path, separator, revision = reference.rpartition('@')
    if separator and path.endswith('.md'):
        relative = Path(path)
        old_root = Path('ONTOLOGY_SCORE_C82')
        source = CONTROL / relative
        if relative.is_relative_to(old_root):
            folder, *parts = relative.relative_to(old_root).parts
            source = ONTOLOGY.joinpath(LEGACY_SOURCE_FOLDERS.get(folder, folder), *parts)
        kind = 'ontology_source'
    elif reference.endswith('.md'):
        logical = BLUEPRINT / reference
        catalog = json.loads((logical.parent / 'declaration-evidence.json').read_text())
        source = logical.parent / catalog[logical.name]['carrier']
        kind = 'blueprint_declaration'
    else:
        return {'reference': reference, 'kind': 'decision', 'present': None}
    present = source.is_file()
    return {
        'reference': reference,
        'kind': kind,
        'present': present,
        'sha256': hashlib.sha256(source.read_bytes()).hexdigest() if present else None,
        'revision': revision or None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    declarations = {
        f'{directory.relative_to(BLUEPRINT) / name}': evidence['template']
        for directory in (BLUEPRINT, BLUEPRINT / 'relations')
        for name, evidence in json.loads((directory / 'declaration-evidence.json').read_text()).items()
    }
    relations = json.loads((BLUEPRINT / 'inventory.json').read_text())
    rows = []
    for relation in relations:
        sources = [source_evidence(reference) for reference in relation['sources']]
        rows.append({'name': relation['name'], 'authority': relation['authority'],
                     'counterpart_of': relation['counterpart_of'],
                     'declaration': relation['path'], 'sources': sources})
    result = {'component_id': 'C222', 'current_name': 'Ontology Blueprint Beta',
              'engine_name': 'Lean Ontology Engine',
              'declaration_count': len(declarations), 'declarations': sorted(declarations),
              'templates_by_declaration': dict(sorted(declarations.items())),
              'relation_count': len(rows), 'relations': rows,
              'note': 'Source presence and hashes do not establish semantic equivalence or active revision.'}
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
