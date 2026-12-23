"""Settings-driven native startup and shared routing, with an unlisted Project."""

import argparse
import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from native_formal_spec_handoff import ENDPOINT_WITH_SPEC, all_grants
from native_project_chain_process import publish_observed_edit
from runtime_canon_refresh_process import readback
from runtime_readiness_process import ImageBasis, setup
from runtime_service_lifecycle_process import ENDPOINT, MARKER, rebuild
from runtime_shared_routing_process import check_wire

from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.ENGINE_RUNTIME_C201.project_discovery import (
    start_enabled_projects,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.PROCESSORS_C204.ARCHITECTURE_C215.local_lean_compiler import (
    LocalLeanCompiler,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.tests.native_projection_fixture import (
    SPEC,
)


def seed(root, declaration, studio):
    control = root / '_anechoic_anechoic'
    control.mkdir(parents=True)
    (root / declaration.name).write_bytes(declaration.read_bytes())
    (control / studio.name).write_bytes(studio.read_bytes())
    (control / ENDPOINT).write_text(ENDPOINT_WITH_SPEC, encoding='utf-8')
    return root


def settings(path, roots):
    path.write_text('enabled_projects = ' + json.dumps(list(map(str, roots))) + '\n', encoding='utf-8')


def invalid_before_admission(config, a, missing):
    settings(config, (a, missing))

    def not_called(_selection):
        raise AssertionError('Incomplete discovery reached admission')

    try:
        with start_enabled_projects(config, not_called):
            raise AssertionError('Missing declared Project reached startup')
    except ValueError as error:
        assert 'exactly one root Project Declaration' in str(error), error


def issuer(binary, image, scratch, selected_roots):
    def admit(selected):
        assert selected.root in selected_roots and selected.prefix == 'AN' and selected.identity == 'C00'
        private = scratch / ('native-' + selected.root.name)
        private.mkdir(mode=0o700)
        owner, _, _ = setup(binary, private, image, 'ready', extra_grants=all_grants, project_id=selected.root.name,
                            prepared_project=(selected.root, selected.control, selected.declaration))
        return owner

    return admit


def verify_live(owners, bindings, children, image, blueprint, compiler, unlisted):
    a, b = owners
    (_, token_a), (_, token_b) = bindings
    backend, mcp = children
    readback(a, 1, MARKER)
    readback(b, 1, MARKER)
    rebuild(a, image, blueprint, compiler)
    asyncio.run(check_wire(backend, mcp, a, b, token_a, token_b, unlisted=unlisted))
    prior = b.readiness
    assert prior is not None and a.readiness is None
    marker = 'Project B after DB A stop'
    (b.admission.control_root / ENDPOINT).write_text(ENDPOINT_WITH_SPEC.replace(MARKER, marker), encoding='utf-8')
    assert publish_observed_edit(b, 'peer-edit', 'g2', prior) == b.readiness
    readback(b, 2, marker)


def check(binary, image, declaration, studio, blueprint):
    with TemporaryDirectory(prefix='beta-discovery-', dir='/tmp') as scratch:
        root = Path(scratch).resolve()
        a, b, unlisted = (seed(root / name, declaration, studio) for name in ('one', 'two', 'unlisted'))
        missing = root / 'missing'
        missing.mkdir()
        config = root / '.anechoic_global_runtime_settings.toml'
        invalid_before_admission(config, a, missing)
        print('PASS missing enabled declaration rejected before issuing grants', flush=True)
        settings(config, (a, b, a))
        compiler = LocalLeanCompiler(image.lean, root / 'compiler', SPEC.parent / '_SPEC/FORMAL_LEAN/policy-library')
        with start_enabled_projects(config, issuer(binary, image, root, (a, b))) as (owners, bindings, children):
            assert tuple(owner.admission.project_root for owner in owners) == (a, b)
            assert children is not None and not (root / ('native-' + unlisted.name)).exists()
            print('PASS C201 discovered only enabled declarations and started one shared pair', flush=True)
            verify_live(owners, bindings, children, image, blueprint, compiler, unlisted)
        assert all(child.process.poll() is not None for child in children)
        for owner in owners:
            assert owner.process is not None and owner.process.poll() is not None
            assert owner.staging is not None and not owner.staging.status.active
        print('PASS settings-driven Stage 1: peer edit after DB exit and orderly shutdown', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('binary', 'model', 'package', 'lean', 'formal_package', 'rule_package', 'root', 'studio', 'blueprint'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    image = ImageBasis(*(getattr(args, key).resolve(strict=True)
                         for key in ('model', 'package', 'lean', 'formal_package', 'rule_package')))
    check(args.binary.resolve(strict=True), image, args.root, args.studio, args.blueprint.resolve(strict=True))
