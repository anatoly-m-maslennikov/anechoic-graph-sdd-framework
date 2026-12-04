use crate::{results, typed_publication};
use serde::Deserialize;
use serde_json::Value;
use std::collections::HashSet;
use std::path::Path;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Grant {
    component: String,
    token: String,
    operations: HashSet<String>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ProjectGrants {
    instance_id: String,
    grants: Vec<Grant>,
    publication: Option<Box<typed_publication::Binding>>,
}

pub enum Admission {
    Scoped(ProjectGrants),
    Fixture(String),
}

fn eligible_caller(component: &str) -> bool {
    component
        .strip_prefix('C')
        .is_some_and(|id| !id.is_empty() && id.bytes().all(|c| c.is_ascii_digit()))
        && !matches!(component, "C21" | "C46" | "C115")
}

fn workbench(operation: &str) -> bool {
    results::WORKBENCH_DIRECT.contains(&operation)
        || results::WORKBENCH_INTERFACE.contains(&operation)
}

fn workbench_save(operation: &str) -> bool {
    results::WORKBENCH_SAVE.contains(&operation)
}

fn selected_grant(grant: &Grant) -> bool {
    let operations = &grant.operations;
    match grant.component.as_str() {
        "C45" => {
            (operations.len() == 1
                && [
                    "startup_publication",
                    "atom_publication",
                    "atom_basis",
                    "rebuild_basis",
                    "atom_audit_basis",
                    "atom_audit_publication",
                    "rebuild_publication",
                ]
                .iter()
                .any(|op| operations.contains(*op)))
                || operations.iter().all(|op| workbench(op))
                || operations.iter().all(|op| workbench_save(op))
        }
        "C111" => operations.len() == 1 && operations.contains("select"),
        _ => false,
    }
}

impl Admission {
    pub fn scoped(
        data: &str,
        instance: &str,
        socket: &Path,
        await_startup: bool,
        profile: typed_publication::Profile,
    ) -> Result<Self, &'static str> {
        let mut grants: ProjectGrants =
            serde_json::from_str(data).map_err(|_| "Invalid Project grant file")?;
        let mut tokens = HashSet::new();
        if grants.instance_id != instance
            || grants.grants.is_empty()
            || (profile != typed_publication::Profile::Native && grants.publication.is_none())
            || !grants.grants.iter().all(|grant| {
                eligible_caller(&grant.component)
                    && grant.token.len() >= 32
                    && grant
                        .token
                        .bytes()
                        .all(|c| c.is_ascii_alphanumeric() || c == b'-' || c == b'_')
                    && tokens.insert(&grant.token)
                    && !grant.operations.is_empty()
                    && if grants.publication.is_some() {
                        selected_grant(grant)
                    } else {
                        grant.operations.iter().all(|operation| {
                            !matches!(
                                operation.as_str(),
                                "startup_publication"
                                    | "atom_publication"
                                    | "atom_basis"
                                    | "rebuild_publication"
                                    | "rebuild_basis"
                                    | "graph_publication"
                                    | "atom_audit_basis"
                                    | "atom_audit_publication"
                            )
                        })
                    }
            })
        {
            return Err("Invalid Project grant binding");
        }
        if let Some(binding) = &mut grants.publication {
            let has_operation = |check: fn(&str) -> bool| {
                grants
                    .grants
                    .iter()
                    .filter(|grant| grant.operations.iter().any(|op| check(op)))
                    .count()
            };
            let audit_basis = has_operation(|op| op == "atom_audit_basis");
            let audit_publication = has_operation(|op| op == "atom_audit_publication");
            if !await_startup
                || audit_basis != audit_publication
                || audit_basis > 1
                || (audit_basis != 0
                    && profile != typed_publication::Profile::DeclaredContentFixture)
                || has_operation(workbench) > 1
                || has_operation(workbench_save) > 1
                || ["rebuild_basis", "rebuild_publication"]
                    .iter()
                    .any(|operation| {
                        grants
                            .grants
                            .iter()
                            .filter(|grant| grant.operations.contains(*operation))
                            .count()
                            > 1
                    })
                || ["startup_publication", "atom_publication", "atom_basis"]
                    .iter()
                    .any(|operation| {
                        grants
                            .grants
                            .iter()
                            .filter(|grant| grant.operations.contains(*operation))
                            .count()
                            != 1
                    })
                || grants
                    .grants
                    .iter()
                    .filter(|grant| grant.component == "C111")
                    .count()
                    > 1
            {
                return Err("Invalid C115 Runtime publication grants");
            }
            binding.profile = profile;
            binding
                .selection
                .check_observed_schema_mode()
                .map_err(|_| "Selected C115 supports only observed Header schema mode 2")?;
            binding
                .check(instance, socket)
                .map_err(|_| "Invalid C115 Runtime publication binding")?;
        }
        Ok(Self::Scoped(grants))
    }

    pub(crate) fn query_only(
        data: &str,
        instance: &str,
        socket: &Path,
    ) -> Result<Self, &'static str> {
        let admission = Self::scoped(
            data,
            instance,
            socket,
            false,
            typed_publication::Profile::Native,
        )?;
        let Self::Scoped(project) = &admission else {
            return Err("Invalid query-only grants");
        };
        if project.publication.is_some()
            || project
                .grants
                .iter()
                .any(|grant| match grant.component.as_str() {
                    "C45" => grant.operations.iter().any(|op| {
                        !matches!(
                            op.as_str(),
                            "check" | "run" | "page" | "pin" | "unpin" | "drop"
                        )
                    }),
                    "C111" => grant.operations.len() != 1 || !grant.operations.contains("select"),
                    _ => true,
                })
        {
            return Err("Invalid query-only grants");
        }
        Ok(admission)
    }

    pub(crate) fn publication(&self) -> Option<&typed_publication::Binding> {
        match self {
            Self::Scoped(project) => project.publication.as_deref(),
            Self::Fixture(_) => None,
        }
    }

    pub fn permits(
        &self,
        path: &str,
        caller: Option<&str>,
        authorization: Option<&str>,
        body: &[u8],
    ) -> bool {
        let token = authorization.and_then(|value| value.strip_prefix("Bearer "));
        match self {
            Self::Fixture(expected) => {
                typed_publication::route(path).is_none()
                    && !matches!(
                        path,
                        "/database/atom-basis"
                            | "/database/atom-audit-basis"
                            | "/database/rebuild-basis"
                            | "/database/lifecycle-catalog"
                            | "/database/lifecycle-atom-path"
                    )
                    && caller.is_none()
                    && (matches!(path, "/database/read" | "/database")
                        || token.is_some_and(|value| equal(value.as_bytes(), expected.as_bytes())))
            }
            Self::Scoped(project) => {
                let (Some(caller), Some(token)) = (caller.filter(|id| eligible_caller(id)), token)
                else {
                    return false;
                };
                let allows = |operation: &str| {
                    project.grants.iter().any(|grant| {
                        grant.component == caller
                            && grant.operations.contains(operation)
                            && equal(token.as_bytes(), grant.token.as_bytes())
                    })
                };
                if project.publication.is_some() {
                    if path == "/database" {
                        return caller == "C45"
                            && results::selected_grant(body, &project.instance_id)
                                .is_some_and(|operation| allows(&operation));
                    }
                    let operation = if let Some((operation, _)) = typed_publication::route(path) {
                        operation.grant()
                    } else {
                        match path {
                            "/database/atom-basis" => "atom_basis",
                            "/database/atom-audit-basis" => "atom_audit_basis",
                            "/database/rebuild-basis" => "rebuild_basis",
                            "/database/lifecycle-catalog" | "/database/lifecycle-atom-path" => {
                                "select"
                            }
                            _ => return false,
                        }
                    };
                    return allows(operation);
                }
                let Ok(request) = serde_json::from_slice::<Value>(body) else {
                    return false;
                };
                let operation = match path {
                    "/database/lifecycle-catalog" | "/database/lifecycle-atom-path"
                        if caller == "C111" =>
                    {
                        "select"
                    }
                    "/database/read" => "select",
                    "/database/write" => "transaction",
                    "/database" => match request["operation"].as_str() {
                        Some("run") if request["kwargs"]["save"].as_bool() == Some(true) => {
                            "run_save"
                        }
                        Some(operation)
                            if !matches!(
                                operation,
                                "select"
                                    | "transaction"
                                    | "startup_publication"
                                    | "atom_publication"
                                    | "rebuild_publication"
                                    | "rebuild_basis"
                                    | "run_save"
                            ) =>
                        {
                            operation
                        }
                        _ => return false,
                    },
                    _ => return false,
                };
                request["instance_id"].as_str() == Some(&project.instance_id) && allows(operation)
            }
        }
    }
}

fn equal(a: &[u8], b: &[u8]) -> bool {
    let mut diff = a.len() ^ b.len();
    for i in 0..a.len().max(b.len()) {
        diff |= (a.get(i).copied().unwrap_or(0) ^ b.get(i).copied().unwrap_or(0)) as usize;
    }
    diff == 0
}
