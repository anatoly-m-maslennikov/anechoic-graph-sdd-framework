"""Input boundary for C218's Decision-only live Stage 1 binding."""

import re
from dataclasses import dataclass

CREATE_UPDATE = 'atom_lifecycle_create_update_atom'
CHANGE_STATUS = 'atom_lifecycle_change_atom_status'
ATOM_ID = re.compile(r'[A-Z][A-Z0-9]*-S-[1-9][0-9]*', re.ASCII)
DRAFT = re.compile(r'(?P<id>[A-Z][A-Z0-9]*-S-[1-9][0-9]*)@(?P<version>[1-9][0-9]*)-draft', re.ASCII)
MAX_VERSION = (1 << 64) - 1


@dataclass(frozen=True)
class CreateDecision:
    owner: str
    tier: int
    viewpoint: str
    summary: str
    content: str


@dataclass(frozen=True)
class EditDecision:
    atom_id: str
    version: int
    expected_updated_at: str
    summary: str | None
    content: str | None


@dataclass(frozen=True)
class ReadyDecision:
    atom_id: str
    version: int


def require_text(value, field, *, multiline=False):
    if not isinstance(value, str) or not value.strip() or '\x00' in value:
        raise ValueError(f'Expected nonempty {field}')
    if not multiline and ('\n' in value or '\r' in value):
        raise ValueError(f'Expected one line for {field}')
    return value


def require_version(value):
    if type(value) is not int or not 1 <= value <= MAX_VERSION:
        raise ValueError('Expected an explicit admitted revision version')
    return value


def create_request(args):
    header = args.get('header')
    if not isinstance(header, dict) or header.keys() != {'atom_family', 'container', 'tier', 'context'}:
        raise ValueError('Expected the authored Decision header fields')
    if header['atom_family'] != 'SPEC' or type(header['tier']) is not int or header['tier'] < 0:
        raise ValueError('Expected a Specification Decision with an authored tier')
    container, context = header['container'], header['context']
    if not isinstance(container, dict) or container.keys() != {'component'}:
        raise ValueError('Select the Decision owner by Component identity')
    if (not isinstance(context, dict) or context.keys() != {'template', 'viewpoint'}
            or context['template'] != 'decision'):
        raise ValueError('Only the Decision template is admitted')
    owner = require_text(container['component'], 'Component identity')
    if re.fullmatch(r'C[0-9]+', owner, re.ASCII) is None:
        raise ValueError('Invalid Component identity')
    return CreateDecision(owner, header['tier'], require_text(context['viewpoint'], 'Viewpoint'),
                          require_text(args.get('summary'), 'Summary'),
                          require_text(args.get('content'), 'content', multiline=True))


def edit_request(args):
    selector = require_text(args.get('atom_id'), 'Draft reference')
    match = DRAFT.fullmatch(selector)
    if match is None or len(match['version']) > 20 or args.get('header') is not None:
        raise ValueError('Expected the exact Draft reference without a replacement header')
    summary, content = args.get('summary'), args.get('content')
    if summary is None and content is None:
        raise ValueError('Edit requires Summary or content')
    return EditDecision(match['id'], require_version(int(match['version'])),
                        require_text(args.get('expected_updated_at'), 'last confirmed update marker'),
                        None if summary is None else require_text(summary, 'Summary'),
                        None if content is None else require_text(content, 'content', multiline=True))


def parse_request(tool, args):
    if not isinstance(args, dict):
        raise TypeError('Expected a tool argument object')
    if tool == CHANGE_STATUS:
        if args.keys() != {'atom_id', 'version', 'target_status'} or args['target_status'] != 'ready':
            raise ValueError('Only explicit Decision Draft to Ready is admitted')
        atom_id = require_text(args['atom_id'], 'Atom ID')
        if ATOM_ID.fullmatch(atom_id) is None:
            raise ValueError('Status change requires a bare Specification Atom ID')
        return ReadyDecision(atom_id, require_version(args['version']))
    supported = {'atom_id', 'copy', 'edit', 'expected_updated_at', 'remove_relations', 'header', 'summary', 'content'}
    if tool != CREATE_UPDATE or args.keys() - supported:
        raise ValueError('Unsupported lifecycle tool or arguments')
    if args.get('copy', False) is not False or args.get('remove_relations') is not None:
        raise ValueError('Copy and relation changes are outside the Decision slice')
    if args.get('edit', False) is True:
        return edit_request(args)
    if args.get('edit', False) is not False or args.get('atom_id') is not None or args.get('expected_updated_at') is not None:
        raise ValueError('Only fresh create or exact Draft edit is admitted')
    return create_request(args)
