"""Select Beta Projects from trusted startup settings before opening any DB."""

import json
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path
from secrets import token_urlsafe

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__pub import (
    CEILINGS,
    ReadContext,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.settings_carrier__pub import (
    parse_settings_carrier,
)

from ._staging_binding import (
    canonical_directory,
    identifier,
    verify_project_declaration,
)
from .service_children import start_services


@dataclass(frozen=True)
class ProjectSelection:
    root: Path
    control: Path
    declaration: Path
    identity: str
    prefix: str


def guarded_read(reader, path):
    raw = reader.read(path)
    if raw is None:
        raise ValueError('Missing startup carrier bytes')
    return raw


def enabled_roots(settings_file):
    if settings_file.is_symlink() or settings_file.resolve(strict=True) != settings_file or not settings_file.is_file():
        raise ValueError('Expected an explicit canonical Global Runtime settings file')
    limits = {**CEILINGS, 'max_file_bytes': 4096}
    limits.pop('timeout_seconds', None)
    reader = ReadContext(roots=[str(settings_file.parent)], limits=limits)
    document = parse_settings_carrier(guarded_read(reader, settings_file))
    roots = document.get('enabled_projects')
    if not isinstance(roots, list) or not all(isinstance(root, str) for root in roots):
        raise ValueError('Expected the Beta enabled_projects string array')
    return tuple(Path(root) for root in dict.fromkeys(roots))


def literal_settings(body):
    section = body.partition('\n## Formal Identity\n')[2].split('\n## ', 1)[0].strip()
    opening = '```lean\nimport Lean\n\nopen Lean\n\ndef projectIdentity : Lean.Json := json% '
    delimiter = '\n\ndef projectStartupSettings : Lean.Json := json% '
    if not section.startswith(opening) or not section.endswith('\n```'):
        raise ValueError('Expected literal Project Identity and startup settings')
    identity, separator, settings = section[len(opening):-4].partition(delimiter)
    if not separator:
        raise ValueError('Missing Project startup settings')
    try:
        return json.loads(identity), json.loads(settings)
    except ValueError as error:
        raise ValueError('Invalid literal Project Identity or startup settings') from error


def declaration_selection(root):
    if not canonical_directory(root):
        raise ValueError('Enabled Project root must be a canonical directory')
    limits = {key: value for key, value in CEILINGS.items() if key != 'timeout_seconds'}
    reader = ReadContext(roots=[str(root)], limits=limits)
    candidates = [path for path in reader.inventory_shallow(root)
                  if path.suffix == '.md' and '-PROJECT_DECLARATION--' in path.name]
    if len(candidates) != 1:
        raise ValueError('Enabled Project requires exactly one root Project Declaration')
    (path,) = candidates
    if path.is_symlink() or not path.is_file():
        raise ValueError('Expected a regular root Project Declaration')
    carrier = parse_carrier(guarded_read(reader, path), path)
    body, header = carrier.body, carrier.metadata
    if (header.get('atom_family') != 'SPEC' or header.get('context', {}).get('template') != 'project_declaration'
            or header.get('state', {}).get('status') != 'active'):
        raise ValueError('Expected an Active Project Declaration')
    identity, settings = literal_settings(body)
    try:
        key, name, prefix = identity['id'], identity['name'], settings['prefix']
        mark = {'underscore': '_', 'dot': '.'}[settings['parameters']['root']['prefix']]
        if name != settings['name'] or not all(identifier(v) for v in (key, name, prefix)):
            raise ValueError('Incoherent Project Identity and startup settings')
    except (KeyError, TypeError) as error:
        raise ValueError('Missing Project startup fields') from error
    control = root / (mark + 'anechoic_' + name.casefold())
    if not canonical_directory(control):
        raise ValueError('Expected the declared Project control directory')
    verify_project_declaration(root, control, path)
    return ProjectSelection(root, control, path, key, prefix)


def check_bindings(selections, owners):
    admissions = [owner.admission for owner in owners]
    for selected, admission in zip(selections, admissions, strict=True):
        if (admission.project_root, admission.control_root, admission.project_declaration) != (
                selected.root, selected.control, selected.declaration):
            raise ValueError('Issued Runtime admission does not match the discovered Project')
    for key in ('database_path', 'socket_path', 'server_instance'):
        if len({getattr(admission, key) for admission in admissions}) != len(admissions):
            raise ValueError('Enabled Projects require distinct native bindings')
    if len({admission.scope.instance_id for admission in admissions}) != len(admissions):
        raise ValueError('Enabled Projects require distinct instances')


@contextmanager
def start_enabled_projects(settings_file, admit):
    """The trusted admit port supplies issued authority, not discovery input."""
    selections = tuple(declaration_selection(root) for root in enabled_roots(settings_file))
    owners = tuple(admit(selected) for selected in selections)
    check_bindings(selections, owners)
    if not owners:
        yield (), (), None
        return
    with ExitStack() as stack:
        for owner in owners:
            stack.callback(owner.stop)
            started = owner.start_with_projection('fresh', 'startup', 'g1')
            if not started.projection_reply or started.projection_reply.result is None or owner.readiness is None:
                raise RuntimeError('Enabled Project startup did not confirm readiness')
        bindings = tuple((owner, token_urlsafe(32)) for owner in owners)
        children = stack.enter_context(start_services(owners[0], project_bindings=bindings))
        yield owners, bindings, children
