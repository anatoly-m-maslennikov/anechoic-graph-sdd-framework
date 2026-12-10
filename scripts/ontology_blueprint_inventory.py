#!/usr/bin/env python3
"""Report blueprint manifests and their referenced ontology source revisions."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROL = ROOT / '_anechoic_anechoic'
ONTOLOGY = CONTROL / 'LAYER_1_ONTOLOGY_BLUEPRINT_C82'
BLUEPRINT = ONTOLOGY / 'LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222' / '_SPEC' / 'FORMAL_LEAN'


def source_evidence(reference):
    path, separator, revision = reference.rpartition('@')
    if separator and path.endswith('.md'):
        relative = Path(path)
        old_root = Path('ONTOLOGY_SCORE_C82')
        source = (ONTOLOGY / relative.relative_to(old_root) if relative.is_relative_to(old_root)
                  else CONTROL / relative)
        kind = 'ontology_source'
    elif reference.endswith('.md'):
        source = BLUEPRINT / reference
        kind = 'blueprint_manifest'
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
    manifests = {
        f'{directory.relative_to(BLUEPRINT) / name}': evidence['template']
        for directory in (BLUEPRINT, BLUEPRINT / 'relations')
        for name, evidence in json.loads((directory / 'manifest-evidence.json').read_text()).items()
    }
    relations = json.loads((BLUEPRINT / 'inventory.json').read_text())
    rows = []
    for relation in relations:
        sources = [source_evidence(reference) for reference in relation['sources']]
        rows.append({'name': relation['name'], 'authority': relation['authority'],
                     'counterpart_of': relation['counterpart_of'],
                     'manifest': relation['path'], 'sources': sources})
    result = {'component_id': 'C222', 'current_name': 'Ontology Blueprint Beta',
              'engine_name': 'Lean Ontology Engine',
              'manifest_count': len(manifests), 'manifests': sorted(manifests),
              'templates_by_manifest': dict(sorted(manifests.items())),
              'relation_count': len(rows), 'relations': rows,
              'note': 'Source presence and hashes do not establish semantic equivalence or active revision.'}
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
