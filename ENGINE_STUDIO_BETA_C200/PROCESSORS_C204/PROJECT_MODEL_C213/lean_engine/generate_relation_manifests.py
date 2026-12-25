import argparse
import hashlib
import json
import re
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Generate a scratch Relation catalog from a pinned descriptor."
)
parser.add_argument("descriptor", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument(
    "--blueprint",
    type=Path,
    required=True,
    help="Ontology Blueprint FORMAL_LEAN directory",
)
args = parser.parse_args()
descriptor, output = args.descriptor, args.output
authored_root = args.blueprint.resolve()
if output.resolve() == authored_root:
    raise SystemExit(
        "Generate into a scratch directory. The authored Blueprint uses Draft Atom carriers."
    )
raw = descriptor.read_bytes()
expected_descriptor = (
    "59518d6d4fc7a6877e02e0757a0ccfd80fcedab48a1bd65279858fcb7feccd50"
)
assert hashlib.sha256(raw).hexdigest() == expected_descriptor
model = json.loads(raw)
output.mkdir(exist_ok=True)
directory = output / "relations"
directory.mkdir(exist_ok=True)
sources = {row[1]: row[0] for row in model["declarations"]}


def lean_string(value):
    return json.dumps(value, ensure_ascii=False)


def lean_list(values):
    return "[" + ", ".join(lean_string(value) for value in values) + "]"


def pairs(values):
    return (
        "["
        + ", ".join(
            f"({lean_string(left)}, {lean_string(right)})"
            for left, right in values
        )
        + "]"
    )


def name_of(name):
    assert re.fullmatch("[A-Za-z_]+", name), name
    return name.lower()


def beta_entity_path(path):
    former = "//Manifest//Component Manifest"
    if path.endswith(former):
        return (
            path.removesuffix(former)
            + "//Manifest//Structure Manifest//Component Manifest"
        )
    former_asset = "/Realization/Content Artifacts/Asset"
    if path.endswith(former_asset):
        return (
            path.removesuffix(former_asset)
            + "/Realization/Content Artifacts/Module//Asset"
        )
    return path


def endpoint(spec):
    assert set(spec) <= {"level", "entity_paths", "reference_form"}, spec
    level = spec["level"]
    assert level in {
        "model_entities",
        "instances",
        "model_entities_or_instances",
    }, spec
    fields = [f"level := .{level}"]
    if "entity_paths" in spec:
        paths = [
            path.replace("Graph/Axis//", "Graph/Axis///", 1)
            if path.startswith("Graph/Axis//")
            and path != "Graph/Axis//Meta Axis"
            else path
            for path in spec["entity_paths"]
        ]
        paths = [
            path.removesuffix("//Work Report") + "//Asset//Work Report"
            if path.endswith("//Ticket//Work Report")
            else path
            for path in paths
        ]
        paths = [
            path.removesuffix("//project_config") + "//Project Config"
            if path.endswith("/Atom//project_config")
            else path
            for path in paths
        ]
        fields.append(
            f"allowed_types := {lean_list(map(beta_entity_path, paths))}"
        )
    if "reference_form" in spec:
        fields.append(
            f"reference_form := some {lean_string(spec['reference_form'])}"
        )
    return "{ " + ", ".join(fields) + " }"


def rule(side, spec, applies_to=None):
    fields = [f"side := .{side}"]
    assert set(spec) <= {"target_entity_paths", "targets_per_source"}, spec
    if applies_to is not None:
        fields.append(
            f"applies_to := some {lean_string(beta_entity_path(applies_to))}"
        )
    if "target_entity_paths" in spec:
        paths = map(beta_entity_path, spec["target_entity_paths"])
        fields.append(f"allowed_other_types := some {lean_list(paths)}")
    if "targets_per_source" in spec:
        count = spec["targets_per_source"]
        assert type(count) is int and count >= 0, spec
        fields.append(f"other_count := some ⟨{count}, some {count}⟩")
    return "{ " + ", ".join(fields) + " }"


def claim_reference(subject):
    return sources[subject + ".Constraints"]


scoped_rules = defaultdict(list)
scoped_sources = defaultdict(list)
for subject, binding in model["bindings"]["declarations"]:
    rules = binding["arguments"].get("instance_relation_constraints", {})
    for name, spec in rules.items():
        path = subject.split(" <+ ", 1)[1]
        if path.endswith("//Component Seed Manifest"):
            continue
        scoped_rules[name].append(rule("source", spec, path))
        scoped_sources[name].append(claim_reference(subject))

derived_from_evidence = {
    "IS_DERIVED_FROM",
    "IMPORTS",
    "IS_SIBLING_OF",
    "IS_UPSTREAM_LAYER_FOR",
    "CALLS_API_OF",
    "STARTS_PROCESS_OF",
    "READS_STATE_OWNED_BY",
    "WRITES_STATE_OWNED_BY",
    "PUBLISHES_EVENTS_CONSUMED_BY",
}
known_fields = {
    "relation_name",
    "source_endpoint",
    "target_endpoint",
    "endpoint_pairs",
    "inverse_alias",
    "acyclic",
    "sources_per_target",
    "targets_per_source",
    "forbidden_status_pairs",
    "written_alias",
    "reverse_written_alias",
    "axes",
    "inverse_axes",
    "derived_from",
}
sections = []
inventory = []
names = set()

concern_path_spec = "AN-S-3165@8"
canonical_decision = "Operator decision, AN-T-4215"
package_type = "Graph/Node//Artifact//SSOT//Realization/Structure/Package"
instance_parent_rules = {
    "IS_CONTAINED_BY": (
        [("Atom", "Component"), (package_type, "Component")],
        ["Atom"],
    ),
    "IS_CHILD_OF": (
        [
            ("Atom", "Atom"),
            ("Component", "Component"),
            (package_type, package_type),
        ],
        ["Atom", "Component"],
    ),
}
beta_counterpart_names = {"IS_PARENT_FOR": "IS_PARENT_OF"}
path_notations = {
    "CONTAINS": [("canonical", "/", "source_then_target", concern_path_spec)],
    "HAS_NARROWER": [
        ("canonical", "//", "source_then_target", concern_path_spec)
    ],
    "IS_NARROWER_THAN": [
        ("canonical", "<//", "source_then_target", canonical_decision)
    ],
    "HAS_INSTANCE": [
        ("canonical", "$", "source_then_target", canonical_decision)
    ],
    "HAS_INSTANTIATION": [
        ("canonical", "///", "source_then_target", canonical_decision)
    ],
    "IS_INSTANCE_OF": [
        ("canonical", "<$", "source_then_target", canonical_decision)
    ],
    "IS_PROPERTY_OF": [
        ("canonical", ".", "target_then_source", canonical_decision)
    ],
    "HAS_AXIS_VALUE": [
        ("concern_path", ">|", "source_then_target", concern_path_spec)
    ],
    "IS_AXIS_VALUE_FOR": [
        ("concern_path", "|<", "source_then_target", concern_path_spec)
    ],
}
meanings = {
    "CONTAINS_RECURSIVELY": (
        "Relate a container to any member reached through one or more contains edges.",
        "Materialize recursive containment in the DB.",
    ),
    "IS_DERIVED_FROM": (
        "Relate a derived Artifact to the Carrier content it used.",
        "The target identifies the exact source content version.",
    ),
    "CARRIES_SSOT_FOR": (
        "Relate a Carrier to the Artifact it represents authoritatively.",
        "An Atom binding identifies the exact revision.",
    ),
    "IS_PROPERTY_OF": (
        "Bind an owned Property to one Node or Property.",
        "Declare a global Property at Model scope.",
    ),
    "IS_NARROWER_THAN": (
        "Relate a narrower Model kind to its broader kind.",
        "The narrower kind inherits applicable Property and Relation constraints.",
    ),
    "IS_INSTANCE_OF": (
        "Relate an instance to the Model entity that classifies it.",
        "This applies to instances classified by the Model.",
    ),
    "HAS_AXIS_VALUE": (
        "Assign an Axis value to an admitted Model entity.",
        "Use a value declared by the applicable Axis.",
    ),
    "IS_CONTAINED_BY": (
        "Relate an Atom or Package instance to its direct Component container on a different Model branch.",
        "A Model Manifest can place a declaration under any direct Model parent.",
    ),
    "IS_BLOCKED_BY": (
        "Relate a Ticket Atom to the Ticket Atom that blocks it.",
        "Name the blocking Ticket by its stable Atom ID.",
    ),
    "IS_WORK_REPORT_FOR": (
        "Relate a Work Report to the Task whose execution it records.",
        "Name exactly one Task by its stable Atom ID.",
    ),
    "IS_CHILD_OF": (
        "Relate an Atom, Component or Package instance to a parent in its own family. The parent has the same type or a broader type on its narrowing branch.",
        "A top-level Component has no parent. A Package can also have a Component container.",
    ),
    "IS_REPLACEMENT_FOR": (
        "Relate a successor Atom to one of the predecessors it supersedes.",
        "A replacement Draft identifies the exact predecessor revision.",
    ),
    "SERVES": (
        "Relate an Applicable Principle or Project Contract to its governing purpose.",
        "The target is an admitted Project Manifest or Project Goal.",
    ),
    "CONTRIBUTES_TO": (
        "Relate a Specification to the claim it supports.",
        "Verification establishes whether that claim is satisfied.",
    ),
    "IS_SOLUTION_FOR": (
        "Relate an Atom to the Contract whose guarantee it implements.",
        "The target identifies the guarantee the source addresses.",
    ),
    "ANSWERS": (
        "Relate a Component Solution to its Component Manifest.",
        "The Solution explains how the Component meets the Manifest's Contract.",
    ),
    "HAS_REALIZATION": (
        "Relate an Atom to a Package or Module that realizes it.",
        "Use the binding declared in the Package's Spec Bind sidecar.",
    ),
    "IMPORTS": (
        "Relate the importing Package to the Package it imports.",
        "Derive the edge from a resolved import occurrence.",
    ),
    "IS_SIBLING_OF": (
        "Relate two distinct Packages with the same immediate parent.",
        "Derive both directions from the shared parent.",
    ),
    "IS_UPSTREAM_LAYER_FOR": (
        "Relate a Package to a higher-layer sibling in the same ordered group.",
        "Derive the edge from the declared layer order.",
    ),
    "CALLS_API_OF": (
        "Relate a calling Package to the Package that owns the called operation.",
        "Derive the edge from a resolved call.",
    ),
    "STARTS_PROCESS_OF": (
        "Relate a launching Package to the Package that owns the entry point.",
        "Derive the edge from a resolved launch site.",
    ),
    "READS_STATE_OWNED_BY": (
        "Relate a reading Package to the Package that owns the resource.",
        "Derive the edge from a resolved read of that resource.",
    ),
    "WRITES_STATE_OWNED_BY": (
        "Relate a writing Package to the Package that owns the resource.",
        "Derive the edge from a resolved write of that resource.",
    ),
    "PUBLISHES_EVENTS_CONSUMED_BY": (
        "Relate a publishing Package to a consuming Package.",
        "Their evidence binds the same event type and channel.",
    ),
    "APPLIES": (
        "Relate an Applicable Principle to the Axiom it applies.",
        "Both endpoints are declared Specification types.",
    ),
}
notation_rows = []
manifest_evidence = {}


def lean_notations(entries):
    return (
        "["
        + ", ".join(
            f"⟨.{context}, {lean_string(symbol)}, .{order}⟩"
            for context, symbol, order, _ in entries
        )
        + "]"
    )


def save(
    name,
    authority,
    counterpart_name,
    references,
    lines,
    notations=(),
    *,
    authored_meaning=None,
):
    assert name not in names
    names.add(name)
    legacy_name = name
    name = name.lower() if authority == "Derived" else name
    identifier = name_of(name)
    if counterpart_name is None and authored_meaning is None:
        lines += [
            "",
            f"def {identifier}_parent : ModelRelationFact :=",
            f"  relation_model_parent {identifier}",
        ]
    code = "\n".join(lines)
    if counterpart_name:
        meaning = (
            f"`{counterpart_name} <--> {name}` names the same Relation in opposite directions.",
            "Materialize the inverse facts in the DB.",
        )
    elif authored_meaning is None:
        meaning = meanings[legacy_name]
    else:
        meaning = authored_meaning
    assert 2 <= len(meaning) <= 3
    for context, symbol, order, source in notations:
        notation_rows.append(
            {
                "symbol": symbol,
                "context": context,
                "relation": name,
                "operand_order": order,
                "source": source,
            }
        )
    md = (
        f"## Summary\n\n{name}\n\n## Meaning\n\n" + "\n".join(meaning) + "\n\n"
    )
    md += "## Formal Declaration\n\n```lean\n" + code + "\n```\n"
    path = directory / f"{name.lower()}.md"
    path.write_text(md)
    manifest_evidence[path.name] = {
        "template": "derived_relation_declaration"
        if authority == "Derived"
        else "relation_declaration",
    }
    sections.append((name, code))
    inventory.append(
        {
            "name": name,
            "authority": authority,
            "counterpart_of": counterpart_name,
            "sources": references,
            "path": str(path.relative_to(output)),
        }
    )


derived_names = (
    derived_from_evidence
    | {
        binding["arguments"]["relation_name"]
        for _, binding in model["bindings"]["declarations"]
        if binding["kind"] == "relation"
        and "derived_from" in binding["arguments"]
    }
    | {
        beta_counterpart_names.get(
            binding["arguments"]["inverse_alias"],
            binding["arguments"]["inverse_alias"],
        )
        for _, binding in model["bindings"]["declarations"]
        if binding["kind"] == "relation"
        and "inverse_alias" in binding["arguments"]
    }
)


def canonical_name(name):
    return name.lower() if name in derived_names else name


for subject, binding in model["bindings"]["declarations"]:
    if binding["kind"] != "relation":
        continue
    arguments = binding["arguments"]
    assert set(arguments) <= known_fields, (subject, arguments)
    name = arguments["relation_name"]
    source = sources[subject]
    source_atom = re.search(r"AN-[SC]-[0-9]+", source).group()
    cases = arguments.get("endpoint_pairs")
    if cases is None:
        cases = [
            {
                key: arguments[key]
                for key in ("source_endpoint", "target_endpoint")
            }
        ]
    if name in {"HAS_AXIS_VALUE", "IS_BLOCKED_BY", "IS_REPLACEMENT_FOR"}:
        cases = deepcopy(cases)
    if name == "IS_REPLACEMENT_FOR":
        for case in cases:
            assert "reference_form" not in case["target_endpoint"]
            case["target_endpoint"]["reference_form"] = "exact_atom_revision"
    if name == "IS_BLOCKED_BY":
        ticket_atom = "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"
        for case in cases:
            for side in ("source_endpoint", "target_endpoint"):
                assert case[side]["entity_paths"] == [ticket_atom + "//Task"]
                case[side]["entity_paths"] = [ticket_atom]
    if name == "HAS_AXIS_VALUE":
        for case in cases:
            paths = case["source_endpoint"].get("entity_paths", [])
            if "Graph/Node//Actor" in paths:
                paths[paths.index("Graph/Node//Actor")] = "Actor"
    rules = list(scoped_rules[name])
    references = [source, *scoped_sources[name]]
    for field, side in (
        ("sources_per_target", "target"),
        ("targets_per_source", "source"),
    ):
        if field in arguments:
            rules.append(rule(side, {"targets_per_source": arguments[field]}))
    if name in instance_parent_rules:
        permitted_pairs, bounded_sources = instance_parent_rules[name]
        cases = [
            {
                "source_endpoint": {
                    "level": "instances",
                    "entity_paths": [child],
                },
                "target_endpoint": {
                    "level": "instances",
                    "entity_paths": [parent],
                },
            }
            for child, parent in permitted_pairs
        ]
        rules = [
            f"{{ side := .source, applies_to := some {lean_string(child)}, other_count := some ⟨0, some 1⟩ }}"
            for child in bounded_sources
        ]
        references = [
            source,
            canonical_decision,
            "atom-parent-relations-constraint-manifest.md",
            "package-model-manifest.md",
        ]
        if name == "IS_CHILD_OF":
            references.append("component-parent-property-manifest.md")
    if name == "IS_PROPERTY_OF":
        cases = [
            {
                "source_endpoint": {
                    "level": "model_entities",
                    "entity_paths": ["Property"],
                },
                "target_endpoint": {
                    "level": "model_entities",
                    "entity_paths": ["Node", "Property"],
                },
            }
        ]
        rules.append("{ side := .source, other_count := some ⟨0, some 1⟩ }")
    if name in derived_from_evidence:
        definition = f".from_evidence {lean_string(source_atom)}"
    elif "derived_from" in arguments:
        definition = f".transitive_closure_of {lean_string(canonical_name(arguments['derived_from']))}"
    else:
        definition = ".ssot"
    authority = "SSOT" if definition == ".ssot" else "Derived"
    lines = [
        f"def {name_of(name)} : Relation where",
        f"  name := {lean_string(canonical_name(name))}",
        "  endpoints := [",
    ]
    for case in cases:
        assert set(case) == {"source_endpoint", "target_endpoint"}, case
        lines += [
            f"    {{ source := {endpoint(case['source_endpoint'])}",
            f"      target := {endpoint(case['target_endpoint'])} }},",
        ]
    lines[-1] = lines[-1].removesuffix(",")
    lines += ["  ]", f"  definition := {definition}"]
    if arguments.get("acyclic"):
        lines.append("  acyclic := true")
    if rules:
        lines += ["  endpoint_constraints := ["]
        lines += [f"    {entry}," for entry in rules]
        lines[-1] = lines[-1].removesuffix(",")
        lines.append("  ]")
    notations = path_notations.get(name, [])
    if notations:
        lines.append(f"  short_notations := {lean_notations(notations)}")
    if "axes" in arguments:
        lines.append(f"  axes := {pairs(arguments['axes'].items())}")
    if "forbidden_status_pairs" in arguments:
        lines.append(
            f"  forbidden_status_pairs := {pairs(arguments['forbidden_status_pairs'])}"
        )
    if name == "IS_BLOCKED_BY":
        references.insert(1, canonical_decision)
    save(name, authority, None, references, lines, notations)
    if "inverse_alias" in arguments:
        legacy_inverse = arguments["inverse_alias"]
        inverse = beta_counterpart_names.get(legacy_inverse, legacy_inverse)
        code = f"def {name_of(inverse)} := counterpart_relation {lean_string(canonical_name(inverse))} {name_of(name)}"
        assert (
            arguments.get("inverse_axes") == arguments.get("axes")
            or "inverse_axes" not in arguments
        )
        inverse_notations = path_notations.get(inverse, [])
        if inverse_notations:
            code += (
                f"\n  (short_notations := {lean_notations(inverse_notations)})"
            )
        inverse_sources = (
            references if name in instance_parent_rules else [source]
        )
        save(
            inverse,
            "Derived",
            canonical_name(name),
            inverse_sources,
            [code],
            notations=inverse_notations,
        )

assert len(inventory) == 51
assert len(names) == len(inventory)
descriptor_endpoints = {
    beta_counterpart_names.get(name, name): entry
    for name, entry in model["bindings"]["endpoints"].items()
}
assert names == set(descriptor_endpoints)
for item in inventory:
    arguments, reversed_endpoint = descriptor_endpoints[item["name"].upper()]
    assert reversed_endpoint == (item["counterpart_of"] is not None)
    assert (
        arguments["relation_name"]
        == (item["counterpart_of"] or item["name"]).upper()
    )

beta_relations = [
    ("IS_INSTANTIATION_OF", "SSOT", [canonical_decision]),
    ("HAS_INSTANTIATION", "Derived", [canonical_decision]),
    ("HAS_FORMAL_SPEC", "Derived", ["component-architecture-binding.md"]),
    (
        "HAS_ENDPOINTS",
        "Derived",
        ["component-endpoint-references-manifest.md"],
    ),
    (
        "IS_CONSTRAINT_FOR",
        "SSOT",
        [
            "atom-revision-identity-population-constraint-manifest.md",
            "atom-summary-population-constraint-manifest.md",
        ],
    ),
]
for name, authority, references in beta_relations:
    authored_relations = authored_root / "relations"
    catalog = json.loads(
        (authored_relations / "declaration-evidence.json").read_text()
    )
    beta_manifest = (
        authored_relations / catalog[f"{name_of(name)}.md"]["carrier"]
    )
    _, meaning = beta_manifest.read_text().split("\n## Meaning\n\n", 1)
    meaning, code = meaning.split("\n\n## Formal Declaration\n\n```lean\n", 1)
    counterpart = (
        "IS_INSTANTIATION_OF" if name == "HAS_INSTANTIATION" else None
    )
    while code.startswith("import "):
        code = code.partition("\n")[2]
    save(
        name,
        authority,
        counterpart,
        references,
        code.removesuffix("\n```\n").splitlines(),
        path_notations.get(name, []),
        authored_meaning=meaning.splitlines(),
    )

end = "\nend Anechoic.RelationModel\n"
compiled = "import project_kinds\n\nnamespace Anechoic.RelationModel\n\nopen Anechoic.Model\n\n"
line = compiled.count("\n") + 1
compile_order = sorted(
    zip(inventory, sections, strict=True),
    key=lambda entry: entry[0]["name"] != "IS_INSTANTIATION_OF",
)
for item, (name, code) in compile_order:
    text = f"-- {name}\n{code}\n\n"
    item["from"] = line + 1
    item["to"] = line + code.count("\n") + 1
    compiled += text
    line += text.count("\n")
relation_entries = [
    name_of(item["name"]) + (".source" if item["counterpart_of"] else "")
    for item in inventory
]
catalog = (
    "def relation_catalog : List Relation := [\n  "
    + ",\n  ".join(relation_entries)
    + "\n]\n\n"
)
checks = Path(__file__).with_name("relation_checks.lean").read_text()
(output / "relation_catalog.lean").write_text(
    compiled + catalog + checks + end
)
(output / "inventory.json").write_text(
    json.dumps(inventory, ensure_ascii=False, indent=2) + "\n"
)
(directory / "declaration-evidence.json").write_text(
    json.dumps(manifest_evidence, ensure_ascii=False, indent=2, sort_keys=True)
    + "\n"
)

keys = {(row["context"], row["symbol"]) for row in notation_rows}
assert len(keys) == len(notation_rows) == 9
context_order = {"canonical": 0, "concern_path": 1}
notation_rows.sort(
    key=lambda row: (context_order[row["context"]], row["symbol"])
)
(output / "short_notations.json").write_text(
    json.dumps(notation_rows, ensure_ascii=False, indent=2) + "\n"
)
for legacy_name in beta_counterpart_names:
    (directory / f"{name_of(legacy_name)}.md").unlink(missing_ok=True)
