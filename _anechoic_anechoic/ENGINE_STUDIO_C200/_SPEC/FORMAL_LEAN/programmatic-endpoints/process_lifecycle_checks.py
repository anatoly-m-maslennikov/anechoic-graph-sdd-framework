"""Emit Lean role checks for the registered top-level Studio processes."""

import json
import re
import sys
from pathlib import Path

RESIDENT = frozenset({'C201', 'C202', 'C206', 'C207'})
ROLE = re.compile(r'^def process_lifecycle_role : String := "([a-z_]+)"$', re.MULTILINE)


def render(components):
    lines = ['import BehaviorTraits.observe_events_as_a_resident_process',
             'open FormalSpec.Api.ProcessLifecycle']
    seen = set()
    for component, source in components.items():
        # Examine only the Formal Contract. Ignore prose and unrelated code blocks.
        contract = source.partition('\n## Formal Contract\n')[2].split('\n## ', 1)[0]
        roles = ROLE.findall(contract)
        mentions = re.findall(r'^def process_lifecycle_role\b', contract, re.MULTILINE)
        if len(roles) != len(mentions) or len(roles) > 1 or (roles and component not in RESIDENT):
            raise ValueError(f'{component}: invalid or non-process lifecycle adoption')
        if roles:
            seen.add(component)
            lines.append(f'#guard "{roles[0]}" == Role.key .residentRequest')
    if seen != RESIDENT:
        raise ValueError(f'Missing process lifecycle adoption: {sorted(RESIDENT - seen)}')
    return '\n'.join(lines) + '\n'


def registered_sources(repo, registry):
    try:
        entries = json.loads(registry.read_text())['components']
    except (OSError, KeyError, ValueError) as error:
        raise ValueError('Cannot read the Studio process-role registry') from error
    return {entry['component_id']: (repo / entry['path']).read_text() for entry in entries}


if __name__ == '__main__':
    repo, registry = map(Path, sys.argv[1:])
    print(render(registered_sources(repo, registry)), end='')
