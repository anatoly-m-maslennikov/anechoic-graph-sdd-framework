"""Try to prove invalid Endpoint Contracts and retain Lean's verdict for each."""

import json
import os
import re
import subprocess


FIXTURES = """
private def valid_ipc : IpcContract {} where
  input := .call "test"
  output := PeerReply
  typed_errors := peer_errors
  side_effects := .none
  binding := ⟨.unix_domain_socket, "TEST_SOCKET", "json_lines"⟩
  call_scope := .process

private def ungranted_client : ContractEntry where
  owner := client.owner
  access := {}
  contract := {
    input := client.contract.input, output := client.contract.output, typed_errors := client.contract.typed_errors,
    side_effects := .none, calls := [call], delegated_effects := [.write_db "canon.model"] }

private def file_provider : ContractEntry where
  owner := provider.owner
  access := { imports := [.file_adapter .rw] }
  contract := {
    input := provider.contract.input, output := provider.contract.output, typed_errors := provider.contract.typed_errors,
    side_effects := .from_access (.file .rw), caller := provider.contract.caller }

example : valid_ipc.valid = true := by native_decide
example : call_admitted { client with contract := {
    client.contract with delegated_effects := [.write_files] } }
    file_provider (.component "Client") call = true := rfl
"""

ISOLATED_CLAIMS = {
    "read_without_adapter": 'Access.valid { db.ro := ["canon.model"] }',
    "write_without_adapter": 'Access.valid { db.rw := ["canon.model"] }',
    "write_using_read_adapter": 'Access.valid { imports := [.db_adapter .ro], db.rw := ["canon.model"] }',
    "unnamed_endpoint": '({ client.contract with input := .call "" }).valid',
    "whitespace_endpoint": '({ client.contract with input := .call " " }).valid',
    "blank_module_name": 'Access.valid { imports := [.module " "] }',
    "db_effect_without_target": (
        '(show ApcContract { imports := [.db_adapter .rw] } from'
        ' { input := .call "write", output := PeerReply, typed_errors := peer_errors,'
        ' side_effects := .from_access (.db .rw) }).valid'
    ),
    "file_effect_with_read_access": (
        '(show ApcContract { imports := [.file_adapter .ro] } from'
        ' { input := .call "write", output := PeerReply, typed_errors := peer_errors,'
        ' side_effects := .from_access (.file .rw) }).valid'
    ),
    "blank_ipc_address": '({ valid_ipc with binding.address_setting := " " }).valid',
    "blank_ipc_protocol": '({ valid_ipc with binding.message_protocol := "" }).valid',
}

PARENT_CHILD_CLAIMS = {
    "wrong_child": 'limit.admits parent_of "C3" provider.access',
    "wrong_direct_parent": 'limit.admits (fun _ => some "C9") provider.owner provider.access',
    "missing_direct_parent": 'limit.admits (fun _ => none) provider.owner provider.access',
    "invalid_child_access": 'limit.admits parent_of provider.owner { db.rw := ["canon.model"] }',
    "invalid_parent_limit": (
        '({ limit with ceiling := { db.rw := ["canon.model"] } }).admits parent_of provider.owner {}'
    ),
    "outside_import": 'limit.admits parent_of provider.owner { imports := [.file_adapter .rw] }',
    "outside_call": 'limit.admits parent_of provider.owner { calls := [target] }',
    "outside_read_table": (
        'limit.admits parent_of provider.owner { imports := [.db_adapter .ro], db.ro := ["canon.other"] }'
    ),
    "outside_write_table": (
        'limit.admits parent_of provider.owner { imports := [.db_adapter .rw], db.rw := ["canon.other"] }'
    ),
    "read_limit_escalated_to_write": (
        '({ limit with ceiling.db := { ro := ["canon.model"] } }).admits'
        ' parent_of provider.owner provider.access'
    ),
}

PEER_CLAIMS = {
    "missing_callee": '(resolve_contract [client] target).isSome',
    "wrong_callee_owner": '(resolve_contract [client, provider] { target with owner := "C9" }).isSome',
    "ambiguous_callee": '(resolve_contract [client, provider, provider] target).isSome',
    "caller_missing_access": 'call_admitted ungranted_client provider (.component "Client") call',
    "callee_refuses_caller": 'call_admitted client provider (.component "Outside") call',
    "external_caller": 'call_admitted client provider (.external "Client") call',
    "invalid_caller_contract": (
        'call_admitted { client with contract := { client.contract with input := .call "" } }'
        ' provider (.component "Client") call'
    ),
    "invalid_callee_contract": (
        'call_admitted client { provider with contract := { provider.contract with input := .call "" } }'
        ' (.component "Client") call'
    ),
    "missing_db_effect": (
        'call_admitted { client with contract := { client.contract with delegated_effects := [] } }'
        ' provider (.component "Client") call'
    ),
    "different_db_effect_target": (
        'call_admitted { client with contract := {'
        ' client.contract with delegated_effects := [.write_db "canon.other"] } }'
        ' provider (.component "Client") call'
    ),
    "missing_file_effect": 'call_admitted client file_provider (.component "Client") call',
    "missing_transitive_effect": (
        'call_admitted client { provider with contract := { provider.contract with'
        ' delegated_effects := [.write_files] } } (.component "Client") call'
    ),
    "missing_import": (
        'peer_imports_compatible [] (.component "Client") { imports := [.module "model"] }'
    ),
    "wrong_import_module": (
        'peer_imports_compatible [module_export] (.component "Client") { imports := [.module "other"] }'
    ),
    "ambiguous_import": (
        'peer_imports_compatible [module_export, { module_export with owner := "C9" }]'
        ' (.component "Client") { imports := [.module "model"] }'
    ),
    "import_refuses_component": (
        'peer_imports_compatible [module_export] (.component "Outside") { imports := [.module "model"] }'
    ),
    "external_importer": (
        'peer_imports_compatible [{ module_export with callers := .only [.external "Client"] }]'
        ' (.external "Client") { imports := [.module "model"] }'
    ),
    "missing_import_owner": (
        'peer_imports_compatible [{ module_export with owner := "" }]'
        ' (.component "Client") { imports := [.module "model"] }'
    ),
    "read_export_cannot_satisfy_write_import": (
        'peer_imports_compatible [{ module_export with permission := .db_adapter .ro }]'
        ' (.component "Client") { imports := [.db_adapter .rw] }'
    ),
}

TYPED_CLAIMS = {
    "wrong_request_type": 'call_compatible [client, provider] principals client { call with request := String }',
    "wrong_reply_type": 'call_compatible [client, provider] principals client { call with reply := Nat }',
}


def verify_contract_mutations(lean, root, baseline):
    parent_fixture = (baseline / "ParentChildContractChecks.lean").read_text().split("\n", 1)[1]
    source = ("import ParentChildContracts\n" + (baseline / "PeerContractChecks.lean").read_text()
              + parent_fixture + FIXTURES)
    obligations = {}
    groups = (("isolated", ISOLATED_CLAIMS), ("parent_child", PARENT_CHILD_CLAIMS), ("peer", PEER_CLAIMS))
    cases = [
        (group, name, f"{claim} = true", "by native_decide", "evaluated that the proposition")
        for group, claims in groups for name, claim in claims.items()
    ] + [
        ("peer", name, claim, "⟨rfl, rfl, rfl⟩", "type mismatch")
        for name, claim in TYPED_CLAIMS.items()
    ] + [
        ("peer", "duplicate_endpoint_identity", "(List.map ContractEntry.ref [provider, provider]).Nodup",
         "by decide", "proved that the proposition"),
        ("peer", "unresolved_principal", "call_compatible [client, provider] (fun _ => none) client call",
         "⟨rfl, rfl, rfl⟩", "has no constructors"),
        ("peer", "external_principal_in_component_graph",
         "call_compatible [client, provider] (fun _ => some (.external \"Client\")) client call",
         "⟨rfl, rfl, rfl⟩", "has no constructors"),
    ]
    for group, name, claim, proof, expected in cases:
        source += f"\ntheorem {name} : {claim} :=\n"
        obligations[source.count("\n") + 1] = (group, name, expected)
        source += f"  {proof}\n"

    path = root / "ContractMutations.lean"
    path.write_text(source)
    result = subprocess.run(
        [lean, "-DwarningAsError=true", path.name], cwd=root,
        env={**os.environ, "LEAN_PATH": str(baseline)}, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    log = root / "ContractMutations.log"
    log.write_text(result.stdout)
    diagnostics = re.findall(r"^ContractMutations\.lean:(\d+):\d+: error(?:\([^)]*\))?: (.*)$",
                             result.stdout, re.M)
    rows = {}
    for line, message in diagnostics:
        obligation = obligations.get(int(line))
        if obligation is None or obligation[2] not in message.lower():
            raise RuntimeError(f"Unexpected Lean diagnostic at line {line}: {message}. See {log}")
        group, name, _ = obligation
        rows[name] = {"group": group, "case": name, "line": int(line), "diagnostic": message}
    missing = {name for _, name, _, _, _ in cases} - rows.keys()
    if result.returncode != 1 or missing:
        raise RuntimeError(f"Missing expected rejection for {sorted(missing)}. See {log}")
    (root / "contract-mutations.json").write_text(json.dumps(list(rows.values()), indent=2) + "\n")
    for group, _ in groups:
        count = sum(row["group"] == group for row in rows.values())
        print(f"CAUGHT {count} {group} Contract violations", flush=True)
