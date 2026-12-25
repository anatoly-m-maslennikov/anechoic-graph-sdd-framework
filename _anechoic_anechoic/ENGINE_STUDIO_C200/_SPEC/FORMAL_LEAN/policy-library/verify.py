"""Compile the pilot Specs and reject independently introduced contradictions."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from tempfile import TemporaryDirectory

from behavior_traits import rule_claim_source, trait_sources
from studio_atoms import STUDIO, include_drafts, selected, status
from studio_atoms import atoms as studio_atoms
from contract_mutations import verify_contract_mutations

ROOT = Path(__file__).resolve().parent
BACKEND = "FormalSpecBackend"
CONTRACT = "ModelEngineContract"
MANIFEST = "ModelCompilerManifest"
SOLUTION = "ModelCompilerSolution"
CHECKS = "SpecConsistency"
IDEMPOTENCY = "IdempotencyControl"
ERROR_POLICY = "Policies/classify_invalid_input_and_internal_errors"
POLICY_FILENAME = re.compile(r".+-(?:[A-Z0-9_]+-)*POLICY--([a-z0-9]+(?:-[a-z0-9]+)*)\.md")
RULE_FOUNDATION = {"Lean", BACKEND}
CONTRACT_CHECKS = ("IsolatedContractChecks", "ParentChildContractChecks", "PeerContractChecks", "ReplyTraitChecks")
CONSUMERS = ("SolutionEntryChecks", "ModelCompilerRecords", SOLUTION, CHECKS, *CONTRACT_CHECKS, "CheckDeclaredBehavior", "PilotGuarantees",
             "ModelEngineFixtures", "ModelEngineChecks", IDEMPOTENCY, "IdempotencyCounterexample", "FixtureTrait", "ExtensionControl")


def lean_section(atom, heading):
    marker = f"\n## {heading}\n"
    source = atom.read_text()
    if source.count(marker) != 1:
        raise ValueError(f"{atom}: expected one {heading} section")
    section = source.split(marker, 1)[1].split("\n## ", 1)[0]
    return lean_block(atom, heading, section)


def lean_block(atom, heading, section):
    _, opening, body = section.partition("\n```lean\n")
    code, closing, _ = body.partition("\n```")
    if not opening or not closing or not code.strip():
        raise ValueError(f"{atom}: expected a closed, nonempty Lean block in {heading}")
    return code + "\n"


def component_contract(folder, pattern):
    atom, = (path for path in studio_atoms(STUDIO / folder) if path.match(pattern))
    access = lean_section(atom, "Formal Access") if "-COMPONENT_DECLARATION--" in atom.name else ""
    return access + lean_section(atom, "Formal Contract")


def policy_sources(drafts=None):
    policies = {}
    names = set()
    candidates = sorted(drafts.glob("*.md")) if drafts is not None else studio_atoms(STUDIO)
    for atom in candidates:
        if not atom.match("*-POLICY--*.md"):
            continue
        source = atom.read_text()
        match = POLICY_FILENAME.fullmatch(atom.name)
        prefix, boundary, rest = source.partition("---\n")
        header, closing, body = rest.partition("\n---\n")
        if prefix or not boundary or not closing or not match or not {
            "Atom Family: SPEC", "  Template: policy", "  IS_CONTAINED_BY: C200"
        } <= set(header.splitlines()):
            raise ValueError(f"{atom}: expected a C200 Policy Draft with a Lean-compatible slug")
        module = "Policies/" + match[1].replace("-", "_")
        if module in names:
            raise ValueError(f"{atom}: duplicate Policy module {module}")
        names.add(module)
        code = rule_claim_source(atom, body)
        if code is not None:
            policies[module] = code
    return policies


def rule_imports(lean, libraries):
    # Use the pinned Lean parser (comments, import modifiers, module headers).
    # The parser does not load or elaborate any of the authored modules.
    with TemporaryDirectory(prefix="lean-rule-imports-") as scratch:
        path = Path(scratch)
        request, report = path / "rules.json", path / "imports.json"
        request.write_text(json.dumps(libraries))
        result = subprocess.run(
            [lean, "--run", str(ROOT / "RuleImports.lean"), str(request), str(report)],
            cwd=path, env={**os.environ, "LEAN_PATH": ""}, capture_output=True, text=True,
        )
        if result.returncode or not report.is_file():
            raise ValueError(f"Cannot read Rule import headers: {result.stdout}{result.stderr}")
        return json.loads(report.read_text())


def rule_libraries(lean, traits, policies):
    libraries = {
        **traits,
        **policies,
        "BehaviorTraits": "".join(f"import {name.replace('/', '.')}\n" for name in sorted(traits)),
        "Policies": "".join(f"import {name.replace('/', '.')}\n" for name in sorted(policies)),
    }
    dependencies = {}
    for name, imports in rule_imports(lean, libraries).items():
        dependencies[name] = []
        for imported in imports:
            if imported in RULE_FOUNDATION:
                continue
            dependency = imported.replace(".", "/")
            if dependency in libraries:
                dependencies[name].append(dependency)
            elif imported.startswith(("Policies.", "BehaviorTraits.")):
                raise ValueError(f"{name}: unknown rule import {dependency}")
            else:
                raise ValueError(f"{name}: forbidden rule import {imported}; "
                                 "Rules may import only rule foundations and other Rules")
    try:
        ordered = list(TopologicalSorter(dependencies).static_order())
    except CycleError as error:
        raise ValueError(f"Rule import cycle: {' -> '.join(error.args[1])}") from error
    return {name: libraries[name] for name in ordered}


ENDPOINT_MARKER = re.compile(r"^[ \t]*@\[[^\]\n]*\bendpoint\b", re.M)
ENDPOINT_IDENTITY = re.compile(r"^def endpoint_identity\s*:\s*EndpointIdentity\s*:=\s*(.+)\Z", re.M | re.S)
ENDPOINT_CARRIER = re.compile(r"^  (?:component|IS_CONTAINED_BY): (C[0-9]+)[ \t]*$", re.M)
ATOM_ID = re.compile(r"\b[A-Z][A-Z0-9]*-[A-Z][A-Z0-9]*-\d+\b")
SOLUTION_IMPORTS = re.compile(
    r"^namespace (\S+)\n\n(@\[imports\] def imports : (?:FormalSpec\.)?SolutionImports :=\s*"
    r"\[[^\]]*\])\n\nend \1$",
    re.M,
)
CARRIER_ATOM_ID = re.compile(r"^atom_id: (AN-S-[0-9]+)$", re.M)
CARRIER_VERSION = re.compile(r"^  version: ([1-9][0-9]*)$", re.M)


def package_carrier(atom):
    return "-DECLARED_PACKAGE--" in atom.name or "-DECLARED_PACKAGE_MANIFEST--" in atom.name


def active_carrier_provenance(atom, studio):
    """Return the byte-frozen identity of one current Active carrier."""
    source = atom.read_bytes()
    header = source.decode("utf-8").partition("\n---\n")[0]
    atom_ids = CARRIER_ATOM_ID.findall(header)
    versions = CARRIER_VERSION.findall(header)
    if status(atom) != "active" or len(atom_ids) != 1 or len(versions) != 1:
        raise ValueError(f"{atom}: expected one current Active carrier identity")
    path = atom.relative_to(studio).as_posix()
    if "@" in atom.name or any(part in {"01_draft", "02_ready", "09_archived"} for part in atom.relative_to(studio).parts):
        raise ValueError(f"{atom}: Active carrier path is stale or non-current")
    return path, atom_ids[0], versions[0], hashlib.sha256(source).hexdigest()


def authored_endpoint_records(*, active_only=False):
    studio = ROOT.parents[2]
    rows = []
    marked = []
    ids = set()
    for entry, atom in registered_components():
        if active_only and status(atom) != "active":
            continue
        identity = lean_section(atom, "Formal Identity")
        if "def direct_endpoints :" not in identity:
            continue
        declaration = re.search(
            r'^def direct_endpoints : List \(String × EndpointIdentity\) :=\s*\[(.+?)\]', identity, re.M | re.S)
        if declaration is None:
            raise ValueError(f"{atom}: expected direct Endpoint identities")
        members = re.findall(r'\("(EP[0-9]+)", (⟨[^⟩]+⟩)\)', declaration[1])
        if not members or re.sub(r'\("(EP[0-9]+)", (⟨[^⟩]+⟩)\)|[\s,]', "", declaration[1]):
            raise ValueError(f"{atom}: invalid direct Endpoint identity")
        provenance = active_carrier_provenance(atom, studio) if active_only else None
        for endpoint_id, endpoint in members:
            if endpoint_id in ids:
                raise ValueError(f"{atom}: repeated {endpoint_id}")
            ids.add(endpoint_id)
            path = atom.relative_to(studio).as_posix()
            label = json.dumps(f"{path}#{endpoint_id}", ensure_ascii=False)
            carrier = "none" if provenance is None else "some ⟨" + ", ".join(
                json.dumps(value) for value in provenance) + "⟩"
            rows.append(f"  ⟨{label}, {json.dumps(entry['component_id'])}, {carrier}, ({endpoint})⟩")
        if ENDPOINT_MARKER.search(atom.read_text()):
            marked.append(str(atom))
    for atom in studio_atoms():
        if not package_carrier(atom):
            continue
        if active_only and status(atom) != "active":
            continue
        source = atom.read_text()
        carrier = ENDPOINT_CARRIER.findall(source.partition("\n---\n")[0])
        identity = lean_section(atom, "Formal Identity").strip()
        declaration = ENDPOINT_IDENTITY.search(identity.split("\ndef endpoint_id ", 1)[0].rstrip())
        if len(carrier) != 1 or declaration is None:
            raise ValueError(f"{atom}: expected one endpoint_identity and one carrier owner")
        if "-DECLARED_PACKAGE--" in atom.name:
            endpoint_ids = re.findall(r'^def endpoint_id : String := "(EP[0-9]+)"$', identity, re.M)
            if len(endpoint_ids) != 1 or endpoint_ids[0] in ids:
                raise ValueError(f"{atom}: expected one distinct Endpoint ID")
            ids.add(endpoint_ids[0])
        label = json.dumps(atom.relative_to(studio).as_posix(), ensure_ascii=False)
        provenance = active_carrier_provenance(atom, studio) if active_only else None
        carrier_record = "none" if provenance is None else "some ⟨" + ", ".join(
            json.dumps(value) for value in provenance) + "⟩"
        rows.append(f"  ⟨{label}, {json.dumps(carrier[0])}, {carrier_record}, ({declaration[1]})⟩")
        if ENDPOINT_MARKER.search(source):
            marked.append(str(atom))
    return ",\n".join(rows), marked


def authored_endpoint_checks():
    records, marked = authored_endpoint_records()
    complete = "true" if include_drafts() else "false"
    checks = (
        "import CompleteInventory\nopen Anechoic.Programmatic Anechoic.Programmatic.Endpoint\n"
        f"def authoredEndpoints : List AuthoredEndpointManifest := [\n{records}]\n"
        "#eval do\n"
        f"  match checkAuthoredEndpointManifests authoredEndpoints {complete} with\n"
        "  | .ok () => IO.println s!\"PASS {authoredEndpoints.length} Endpoint and Seed identities in selected Declarations\"\n"
        "  | .error diagnostic => throw (IO.userError diagnostic)\n"
    )
    return checks, "".join(path + "\n" for path in marked)


def active_endpoint_sources():
    records, _ = authored_endpoint_records(active_only=True)
    return (
        "import EndpointAdmission\n\nnamespace Anechoic.Programmatic.Endpoint\n"
        f"def activeEndpointSources : List AuthoredEndpointManifest := [\n{records}]\n"
        "def activeCarrierFor (owner : Component) (name : String) : Option CarrierProvenance :=\n"
        "  match activeEndpointSources.filter (fun manifest =>\n"
        "    manifest.entry.owner == owner && manifest.entry.name == name) with\n"
        "  | [manifest] => manifest.carrier\n"
        "  | _ => none\n"
        "def activeComponentInventory (owner : Component) : SpecInventory :=\n"
        "  selectedComponentInventory (activeEndpointSources.map (·.entry.key)) owner\n"
        "def activeEndpoints : List Contract :=\n"
        "  selectedEndpoints (activeEndpointSources.map (·.entry.key))\n"
        "end Anechoic.Programmatic.Endpoint\n"
    )


def validate_atom_body(atom, source):
    frontmatter, delimiter, body = source.partition("\n---\n")
    if not delimiter or not frontmatter.startswith("---\n"):
        raise ValueError(f"{atom}: expected Atom frontmatter")
    atom_id = ATOM_ID.search(body)
    if atom_id:
        line = frontmatter.count("\n") + body.count("\n", 0, atom_id.start()) + 3
        raise ValueError(f"{atom}:{line}: Atom ID {atom_id[0]} in the body")
    return body


def registered_components():
    project = STUDIO.parents[1]
    entries = json.loads((ROOT.parent / "REGISTRATION.json").read_text())["components"]
    return [(entry, project / entry["path"]) for entry in entries if selected(project / entry["path"])]


def root_runtime_identity_checks(entry, atom, source, viewpoint):
    preamble = 'import Lean\n\nopen Lean\n\ndef componentIdentity : Lean.Json := json% '
    companion = '\n\ndef componentPlacement : Lean.Json := json% '
    identity, separator, placement = source.removeprefix(preamble).partition(companion)
    if not source.startswith(preamble) or not separator:
        raise ValueError(f'{atom}: expected literal root Runtime Identity and placement')
    component = entry['component_id']
    expected = {'id': component, 'parent': entry['parent'], 'name': entry['name'],
                'parameters': {'order': {'ordered': False}, 'execution': 'Multi-Process', 'runtime_role': 'Root Runtime'}}
    try:
        identity_json, placement_json = json.loads(identity), json.loads(placement)
    except json.JSONDecodeError as error:
        raise ValueError(f'{atom}: malformed root Runtime Identity or placement') from error
    if identity_json != expected or placement_json != {
        'component_id': component, 'name': entry['name'], 'layer': entry['layer'], 'viewpoint_whitelist': [viewpoint],
    }:
        raise ValueError(f'{atom}: root Runtime Identity or placement differs from its declaration')
    header = atom.read_text().partition('\n---\n')[0]
    version = re.search(r'^  version: ([0-9]+)$', header, re.M)
    atom_id = re.search(r'^atom_id: (AN-S-[0-9]+)$', header, re.M)
    if version is None or atom_id is None or entry['ref'] != f'{atom_id[1]}@{version[1]}':
        raise ValueError(f'{atom}: registered revision differs from the root Runtime carrier')
    key = entry['key']
    return [f'#guard (identity .{key}).{attribute} == {json.dumps(expected[name])}'
            for attribute, name in (('id', 'id'), ('parentId', 'parent'), ('label', 'name'))]


def component_identity_checks():
    parents = {}
    guards = ["import project.anechoic_structure", "import StudioComponentIdentity", "open Anechoic.Programmatic", ""]
    for entry, atom in registered_components():
        source = lean_section(atom, "Formal Identity")
        prefix = "import StudioComponentIdentity\n"
        component, parent = entry["component_id"], entry["parent"]
        if component in parents:
            raise ValueError(f"{atom}: repeated Component ID {component}")
        carrier = ENDPOINT_CARRIER.findall(atom.read_text().partition("\n---\n")[0])
        if carrier != [parent]:
            raise ValueError(f"{atom}: Formal Identity parent {parent} differs from the carrier")
        scope = "Identity_" + component
        key = entry["key"]
        viewpoint = "SWE" if status(atom) == "active" else "SPEC"
        if key == 'studio':
            guards.extend(root_runtime_identity_checks(entry, atom, source, viewpoint))
            parents[component] = parent
            continue
        if not source.startswith(prefix):
            raise ValueError(f"{atom}: Formal Identity must import StudioComponentIdentity")
        identity = source.removeprefix(prefix)
        if "\ndef direct_endpoints :" in identity:
            authored_endpoint_records(active_only=status(atom) == "active")
            identity = identity.split("\ndef direct_endpoints :", 1)[0].replace(
                "\nopen Anechoic.Programmatic.Endpoint (EndpointIdentity)\n", "\n", 1,
            )
        guards.extend([
            f"namespace {scope}", identity,
            f'#guard componentIdentity.component_id == (identity .{key}).id',
            f'#guard componentIdentity.parent == (identity .{key}).parentId',
            f'#guard componentIdentity.name == (identity .{key}).label',
            f'#guard componentIdentity.layer == some {entry["layer"]} && componentIdentity.ordered',
            f'#guard componentIdentity.viewpoint_whitelist == ["{viewpoint}"]', f"end {scope}", "",
        ])
        parents[component] = parent
    TopologicalSorter({component: [parent] for component, parent in parents.items()}).prepare()
    return "\n".join(guards) + "\n"


def validate_atom_layouts():
    studio = ROOT.parents[2]
    for module in sorted(ROOT.parent.rglob("*.lean")):
        if module != ROOT / "SolutionEntryChecks.lean" and ENDPOINT_MARKER.search(module.read_text()):
            raise ValueError(f"{module}: declare @[endpoint] in its Component or Declared Package Solution")
    for atom in sorted(studio.rglob("*.md")):
        folders = atom.relative_to(studio).parts[:-1]
        if "FORMAL_LEAN" in folders or not selected(atom):
            continue
        source = atom.read_text()
        if not source.startswith("---\n"):
            continue
        body = validate_atom_body(atom, source)
        marked = ENDPOINT_MARKER.findall(body)
        split_component = "-COMPONENT_DECLARATION--" in atom.name
        component = split_component or "-COMPONENT_MANIFEST--" in atom.name
        package = package_carrier(atom)
        split_package = "-DECLARED_PACKAGE--" in atom.name
        if marked and not (component or package):
            raise ValueError(f"{atom}: declare @[endpoint] in its Component or Declared Package Solution")
        solution = "Formal Solution"
        if component:
            expected = ["Summary", "Purpose", "Formal Identity", "Formal Contract"]
            if split_component:
                expected.insert(3, "Formal Access")
            if f"\n## {solution}\n" in body:
                expected.append(solution)
            formal = expected[2:]
        elif package or "-IMPORT_MANIFEST--" in atom.name:
            expected = ["Summary", "Purpose", "Formal Identity", "Formal Contract", solution]
            if split_package:
                expected.insert(3, "Formal Access")
            formal = expected[2:]
        else:
            continue

        sections = re.split(r"^## (.+)\n", body, flags=re.M)
        headings = sections[1::2]
        if headings != expected:
            raise ValueError(f"{atom}: expected sections {', '.join(expected)} in order")
        contents = dict(zip(headings, sections[2::2], strict=True))
        for heading in formal:
            block = r"```lean\n[\s\S]+?\n```"
            if not re.fullmatch(block, contents[heading].strip()) or contents[heading].count("```") != 2:
                raise ValueError(f"{atom}: expected exactly one formal block in {heading}")
        if "```" in contents["Purpose"] or not contents["Purpose"].strip():
            raise ValueError(f"{atom}: expected prose Purpose")
        if component and not split_component and not re.search(r"^def access\b", contents["Formal Contract"], re.M):
            raise ValueError(f"{atom}: declare Access inside the Component Contract")
        if len(marked) != len(ENDPOINT_MARKER.findall(contents.get(solution, ""))):
            raise ValueError(f"{atom}: use @[endpoint] inside the Solution")
        if source.count("@[imports]") != contents.get(solution, "").count("@[imports]"):
            raise ValueError(f"{atom}: use @[imports] inside the Solution")


def library_import_sources():
    libraries = {}
    if include_drafts():
        libraries["IweConsoleBrowserTestImports"] = (ROOT / "IweConsoleBrowserTestImports.lean").read_text()
    for atom in studio_atoms():
        if not package_carrier(atom):
            continue
        heading = "Formal Solution"
        if f"\n## {heading}\n" not in atom.read_text():
            continue
        solution = lean_section(atom, heading)
        declarations = SOLUTION_IMPORTS.findall(solution)
        if len(declarations) != solution.count("@[imports]"):
            raise ValueError(f"{atom}: expected each @[imports] declaration in its Endpoint namespace")
        if declarations:
            slug = atom.stem.split("--", 1)[1].replace("-", "_")
            name = "EndpointImports_" + slug
            if name in libraries:
                raise ValueError(f"{atom}: duplicate Endpoint Solution imports module {name}")
            libraries[name] = "import SolutionImports\n\n" + "\n\n".join(
                f"namespace {scope}\n\n{declaration}\n\nend {scope}\n"
                for scope, declaration in declarations
            )
    return libraries


def library_import_checks(libraries):
    imports = "".join(f"import {module}\n" for module in libraries)
    checks = "".join(f"run_cmd FormalSpec.check_imports_module `{module}\n" for module in libraries)
    coverage = "".join(
        f"run_cmd FormalSpec.check_import_manifest_coverage `{module} ``mainImportManifests\n"
        for module in libraries
    )
    return f"{imports}import MainImportManifestChecks\n\n{checks}{coverage}"


def main_import_manifest_sources():
    manifests = {}
    for atom in studio_atoms():
        if "-IMPORT_MANIFEST--" not in atom.name:
            continue
        sections = [lean_section(atom, f"Formal {heading}") for heading in ("Identity", "Contract", "Solution")]
        namespaces = [re.findall(r"^namespace MainImports\.([a-z][a-z0-9_]*)$", section, re.M)
                      for section in sections]
        if len(namespaces[0]) != 1 or any(item != namespaces[0] for item in namespaces):
            raise ValueError(f"{atom}: expected one common Import Manifest namespace")
        slug, = namespaces[0]
        if slug in manifests:
            raise ValueError(f"{atom}: duplicate Import Manifest namespace {slug}")
        manifests[slug] = "\n".join(sections)
    return manifests


def main_import_manifest_checks(manifests):
    imports = "".join(f"import MainImport_{slug}\n" for slug in manifests)
    declarations = ", ".join(f"MainImports.{slug}.manifest" for slug in manifests)
    return (f"{imports}\ndef mainImportManifests : List FormalSpec.ImportManifest := [{declarations}]\n"
            "#guard FormalSpec.import_manifests_valid mainImportManifests\n")


def compile_sources(lean):
    rules = rule_libraries(lean, trait_sources(), policy_sources())
    import_manifests = main_import_manifest_sources()
    validate_atom_layouts()
    library_imports = library_import_sources()
    return {"DatabaseFailure": (ROOT.parent / "programmatic-spec/DatabaseFailure.lean").read_text(),
            BACKEND: (ROOT / f"{BACKEND}.lean").read_text(),
            **rules,
            "SchemaDefinition": (ROOT / "SchemaDefinition.lean").read_text(),
            "EndpointAccess": (ROOT / "EndpointAccess.lean").read_text(),
            "EndpointContracts": (ROOT / "EndpointContracts.lean").read_text(),
            "ParentChildContracts": (ROOT / "ParentChildContracts.lean").read_text(),
            "PeerContracts": (ROOT / "PeerContracts.lean").read_text(),
            "StudioComponentIdentity": (ROOT / "StudioComponentIdentity.lean").read_text(),
            CONTRACT: component_contract("PROCESSORS_C204", "AN-S-5320-SWE-COMPONENT_DECLARATION--*.md"),
            "LocalDatabaseTypes": (ROOT / "LocalDatabaseTypes.lean").read_text(),
            "LocalDatabase": (ROOT / "LocalDatabase.lean").read_text(),
            "DbServerContract": component_contract(".", "AN-S-5309-SWE-COMPONENT_DECLARATION--*.md"),
            "DbAdapterContract": component_contract(".", "AN-S-5316-SWE-COMPONENT_DECLARATION--*.md"),
            "LocalDatabaseAccessChecks": (ROOT / "LocalDatabaseAccessChecks.lean").read_text(),
            "LocalDatabaseContractChecks": (ROOT / "LocalDatabaseContractChecks.lean").read_text(),
            "SolutionEntry": (ROOT / "SolutionEntry.lean").read_text(),
            "LocalSolution": (ROOT / "LocalSolution.lean").read_text(),
            "SolutionImports": (ROOT / "SolutionImports.lean").read_text(),
            "ImportManifest": (ROOT / "ImportManifest.lean").read_text(),
            **{f"MainImport_{slug}": code for slug, code in import_manifests.items()},
            "MainImportManifestChecks": main_import_manifest_checks(import_manifests),
            **library_imports,
            "LibraryImportChecks": library_import_checks(library_imports),
            **{name: (ROOT / f"{name}.lean").read_text() for name in
               ("DatabaseSolutionSteps", "DbServerSolution", "DbAdapterSolution",
                "DatabaseSolutionFixtures", "DatabaseSolutionReadWriteChecks", "DatabaseSolutionChecks", "DatabaseConnectionChecks",
                "DatabaseSolutionSignature")},
            MANIFEST: (ROOT / f"{MANIFEST}.lean").read_text(),
            **{name: (ROOT / f"{name}.lean").read_text() for name in CONSUMERS}}


READS = '  db.ro := ["atom_processor.mrt_atoms"]\n'
MUTATIONS = [
    ("reply_for_another_invocation", "BehaviorTraits/reply_correlation",
     'expected != "" && reply.invocation_id == expected',
     'expected != "" && !reply.invocation_id.isEmpty',
     "BehaviorTraits/reply_correlation", "ReplyObservation.matches_iff"),
    ("unknown_commit_reported_as_failure", "BehaviorTraits/deliver_every_failure_to_the_caller",
     "if errors.to_list.any is_unknown then .unknown else .failed",
     "if errors.to_list.any is_unknown then .failed else .unknown",
     "ReplyTraitChecks", "unknown_commit_preserves_settlement"),
    ("missing_typed_errors", CONTRACT,
     '  typed_errors := Reply.typed_errors (.invalid_input "Invalid build request")\n', '',
     CONTRACT, "missing_typed_errors"),
    ("missing_endpoint_annotation", "SolutionEntryChecks",
     "@[endpoint] def read", "def read", "SolutionEntryChecks", "requires a definition marked @[endpoint]"),
    ("solution_name_disagrees_with_call", CONTRACT,
     '  input := .call "build_model"\n', '  input := .call "rebuild_model"\n',
     CHECKS, "must match Contract Endpoint"),
    ("solution_import_without_contract_permission", SOLUTION,
     "  [.db_adapter .ro, .db_adapter .rw]\n", "  [.file_adapter .ro]\n",
     CHECKS, "solution_imports_respect_contract"),
    ("typed_error_drops_trace", "BehaviorTraits/typed_errors",
     "| .internal_error cause trace => some (cause, trace)",
     '| .internal_error cause _ => some (cause, "")',
     "BehaviorTraits/typed_errors", "CallError.preserves_internal_cause"),
    ("unrelated_public_trait_evidence", CONTRACT, "traits := [.derive_status_from_errors, .reply_correlation",
     'traits := [⟨"derive_status_from_errors", ⟨fun _ => ULift.{1} Unit, ⟨()⟩⟩⟩, .reply_correlation',
     "IsolatedContractChecks", "public_traits_use_expected_evidence"),
    ("missing_public_callers", CONTRACT, "caller := .any_component", "caller := .only []",
     "IsolatedContractChecks", "public_caller_scope"),
    ("read_as_side_effect", CONTRACT,
     ".from_access (.db .rw)", ".from_access (.db .ro)", CONTRACT, "WriteMode.ro"),
    ("omitted_contract_side_effect", CONTRACT,
     ".from_access (.db .rw)", ".none", "ModelEngineChecks", "contract_effects_match_execution"),
    ("undeclared_read", SOLUTION,
     '[.db "atom_processor.mrt_atoms" .ro]', '[.db "atom_processor.mrt_atoms" .ro, .db "canon.mrt_project" .ro]',
     CHECKS, "solution_respects_db_scope"),
    ("read_outside_scope", CONTRACT, READS, '',
     CHECKS, "solution_respects_db_scope"),
    ("wrong_read_mode", MANIFEST, "access := Contract.access.database_reads",
     'access := [.db "atom_processor.mrt_atoms" .rw]',
     CHECKS, "solution_respects_db_scope"),
    ("unadmitted_applied_hash_write", CONTRACT,
     '    "canon.ops_canon_applied",\n', '', CHECKS, "solution_respects_contract_effects"),
    ("unadmitted_compile_issue_write", CONTRACT,
     ',\n    "canon.ops_canon_compile_issues"', '', CHECKS, "recorder_respects_contract"),
    ("undeclared_record_effect", "ModelCompilerRecords",
     '.db "canon.ops_canon_compile_issues" .rw]', '.db "canon.ops_canon_compile_issues" .rw, .db "canon.mrt_project" .rw]',
     CHECKS, "recorder_respects_contract"),
    ("undeclared_effect", SOLUTION,
     ".finish publication_effects", '.finish (publication_effects ++ [.db "canon.mrt_project" .rw])',
     CHECKS, "solution_respects_contract_effects"),
    ("incompatible_endpoint_output", SOLUTION,
     "(active : ActiveInputs basis) : BuildStep ValidatedCandidate",
     "(active : ActiveInputs basis) : BuildStep (ActiveInputs basis)", SOLUTION, "Application type mismatch"),
    ("wrong_invalid_input_status", ERROR_POLICY,
     '| .invalid_input => (400, "invalid_input")', '| .invalid_input => (500, "invalid_input")',
     ERROR_POLICY, "CallError.invalid_input_http"),
    ("wrong_internal_error_code", ERROR_POLICY,
     '| .internal_error => (500, "internal_error")', '| .internal_error => (500, "invalid_input")',
     ERROR_POLICY, "CallError.internal_error_http"),
    ("failed_with_zero_errors", "BehaviorTraits/derive_status_from_errors", "if report.errors.isEmpty then .done else .failed",
     "if report.errors.isEmpty then .failed else .done", "BehaviorTraits/derive_status_from_errors", "Report.failed_iff_errors"),
    ("skip_compilation", SOLUTION,
     "compile_model basis active fun candidate =>\n"
     "        commit_model_templates_and_applied_hashes attempt_id basis candidate",
     "let _retained_inputs := active\n"
     "      .finish []",
     CHECKS, "solution_success_is_real"),
    ("done_without_commit", SOLUTION,
     ".call (.publish attempt_id basis candidate) fun _ =>\n"
     "    .finish publication_effects",
     "let _retained_inputs := (attempt_id, basis, candidate)\n"
     "  .finish []",
     CHECKS, "solution_success_is_real"),
    ("reply_without_recording", SOLUTION,
     "complete := fun outcome persist =>\n"
     "    let recorded := record_build_outcome attempt_id outcome persist\n"
     "    reply recorded",
     "complete := fun outcome _ => reply outcome",
     "ModelEngineChecks", "solution_records_before_reply"),
    ("false_idempotency", IDEMPOTENCY, "apply_request := fun _ input => input",
     "apply_request := fun state input => state + input", IDEMPOTENCY, "repeat_preserves_state"),
    ("bare_endpoint_wrong_reply", IDEMPOTENCY, "output := Report Empty String", "output := Nat",
     IDEMPOTENCY, "output_is_report"),
    ("discard_reported_errors", "Policies/end_failed_invocations_without_retry_or_fallback",
     "| .error errors => (⟨⟨errors.to_list, warnings⟩, effects⟩, evidence)",
     "| .error _ => (⟨⟨[], warnings⟩, effects⟩, evidence)",
     "BehaviorTraits/deliver_every_failure_to_the_caller", "Graph.error_is_returned"),
    ("elapsed_operation_deadline", SOLUTION, "[.completion_event, .native_db_abort]",
     "[.completion_event, .elapsed_operation_deadline]", "PilotGuarantees", "respects_operation_mechanisms"),
    ("custom_application_rollback", SOLUTION, "[.completion_event, .native_db_abort]",
     "[.completion_event, .application_compensation]", "PilotGuarantees", "respects_operation_mechanisms"),
    ("compare_previous_publication", SOLUTION, "[.completion_event, .native_db_abort]",
     "[.completion_event, .native_db_abort, .compare_previous_publication]",
     "PilotGuarantees", "respects_operation_mechanisms"),
    ("compare_current_state", SOLUTION, "[.completion_event, .native_db_abort]",
     "[.completion_event, .native_db_abort, .compare_current_state]",
     "PilotGuarantees", "respects_operation_mechanisms"),
]

def compile_case(lean, directory, sources, mutation=None):
    directory.mkdir()
    for module, source in sources.items():
        name = f"{module}.lean"
        if mutation and module == mutation[1]:
            _, _, old, new, _, _ = mutation
            if source.count(old) != 1:
                raise ValueError(f"{mutation[0]} requires one exact source match in {name}")
            source = source.replace(old, new)
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
    environment = {**os.environ, "LEAN_PATH": str(directory)}
    for module in sources:
        result = subprocess.run([lean, "-DwarningAsError=true", "-o", f"{module}.olean", f"{module}.lean"],
                                cwd=directory, env=environment, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        (directory / f"{module}.log").write_text(result.stdout)
        if result.returncode:
            return module, result.stdout
    return None, ""

def matches_obligation(directory, module, target, log):
    if target == "missing_typed_errors":
        return re.search(r": error(?:\([^)]*\))?:.*missing.*typed_errors", log, re.I) is not None
    if target == "WriteMode.ro":
        return re.search(r": error(?:\([^)]*\))?:", log) is not None and target in log
    if target == "Application type mismatch":
        return target in log and "ValidatedCandidate" in log
    if target == "Missing cases":
        return target in log and "[]" in log
    if target == "repeat_preserves_state":
        return "Type mismatch" in log and "initial + first + later" in log
    if target == "output_is_report":
        return "replace_contract.output" in log and "Report Empty String" in log
    if target == "requires a definition marked @[endpoint]":
        return target in log and "Contract Endpoint read" in log
    if target == "must match Contract Endpoint":
        return target in log and "Solution.build_model" in log

    lines = (directory / f"{module}.lean").read_text().splitlines()
    if target == "respects_operation_mechanisms":
        first = next(i for i, line in enumerate(lines, 1) if line.lstrip().startswith(f"{target} :="))
        last = next(i for i, line in enumerate(lines, 1) if line.lstrip().startswith("has_confirmed_effects :="))
    else:
        names = (f"theorem {target}", f"theorem {target.split('.')[-1]}")
        first = next(i for i, line in enumerate(lines, 1)
                     if any(line == name or line.startswith(name + " ") for name in names))
        declarations = ("private ", "theorem ", "structure ", "def ")
        last = next((i for i, line in enumerate(lines, 1)
                     if i > first and line.startswith(declarations)), len(lines) + 1)
    diagnostics = re.findall(rf"{Path(module).name}\.lean:(\d+):\d+: error", log)
    return any(first <= int(line) < last for line in diagnostics)


def check_mutation(lean, receipt, sources, mutation):
    name, _, _, _, rejected_module, target = mutation
    directory = receipt / name
    module, log = compile_case(lean, directory, sources, mutation)
    if module != rejected_module or not matches_obligation(directory, module, target, log):
        raise RuntimeError(f"{name} did not fail at {target}: {log}")
    print(f"CAUGHT {name}: {target}", flush=True)
    return {"contradiction": name, "rejected_at": target, "log": f"runs/{name}/{module}.log"}


def verify(lean, root, mutations):
    receipt = root / "runs"
    receipt.mkdir()
    (root / "component_identities.lean").write_text(component_identity_checks())
    (root / "component_contract_paths.txt").write_text("".join(f"{atom}\n" for _, atom in registered_components()))
    sources = compile_sources(lean)
    endpoint_checks, marked_paths = authored_endpoint_checks()
    (root / "authored_endpoints.lean").write_text(endpoint_checks)
    (root / "ActiveEndpointSources.lean").write_text(active_endpoint_sources())
    (root / "marked_endpoint_paths.txt").write_text(marked_paths)
    failed_module, failure = compile_case(lean, receipt / "baseline", sources)
    if failed_module is not None:
        raise RuntimeError(f"{failed_module} failed to compile:\n{failure}")
    count = sum(name.startswith("BehaviorTraits/") for name in sources)
    policies = sum(name.startswith("Policies/") for name in sources)
    print("PASS isolated, parent–child, and peer Contract checks", flush=True)
    print("PASS local DB Server and DB Adapter Contract checks", flush=True)
    print(f"PASS {policies} Policy Atoms, {count} Behavior Trait Atoms, and Model Compiler guarantees",
          flush=True)
    if mutations:
        subprocess.run([sys.executable, "-B", ROOT / "verify_bound_regression.py", lean,
                        root / "bound-regression"], check=True)
        verify_contract_mutations(lean, root, receipt / "baseline")
        with ThreadPoolExecutor(max_workers=2) as pool:
            rows = list(pool.map(lambda mutation: check_mutation(lean, receipt, sources, mutation), MUTATIONS))
        (root / "results.json").write_text(json.dumps(rows, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path)
    parser.add_argument("--mutations", action="store_true")
    parser.add_argument("--report-dir", type=Path)
    args = parser.parse_args()
    lean = args.lean.resolve()
    if args.report_dir is not None:
        root = args.report_dir.resolve()
        root.mkdir()
        verify(lean, root, args.mutations)
    else:
        with TemporaryDirectory(prefix="lean-policies-") as directory:
            verify(lean, Path(directory), args.mutations)


if __name__ == "__main__":
    main()
