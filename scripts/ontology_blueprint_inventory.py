#!/usr/bin/env python3
"""Report blueprint manifests and their referenced ontology source revisions."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCORE = ROOT / '_anechoic_anechoic' / 'ONTOLOGY_SCORE_C82'
BLUEPRINT = SCORE / 'ONTOLOGY_BLUEPRINT_BETA_C222' / '_SPEC' / 'FORMAL_LEAN'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifests = json.loads((BLUEPRINT / 'manifest-evidence.json').read_text())
    relations = json.loads((BLUEPRINT / 'inventory.json').read_text())
    rows = []
    for relation in relations:
        sources = []
        for item in relation['sources']:
            path, separator, revision = item.rpartition('@')
            if not separator or not path.endswith('.md'):
                sources.append({'reference': item, 'kind': 'other', 'present': None})
                continue
            source = ROOT / '_anechoic_anechoic' / path
            sources.append({'reference': item, 'present': source.is_file(),
                            'sha256': hashlib.sha256(source.read_bytes()).hexdigest() if source.is_file() else None,
                            'revision': revision or None})
        rows.append({'name': relation['name'], 'authority': relation['authority'],
                     'counterpart_of': relation['counterpart_of'], 'sources': sources})
    result = {'component_id': 'C222', 'current_name': 'Ontology Blueprint (Beta)',
              'requested_name': '(beta) ontology blueprint (for a studio)',
              'manifest_count': len(manifests), 'manifests': sorted(manifests),
              'relation_count': len(rows), 'relations': rows,
              'note': 'Source presence and hashes do not establish semantic equivalence or active revision.'}
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
