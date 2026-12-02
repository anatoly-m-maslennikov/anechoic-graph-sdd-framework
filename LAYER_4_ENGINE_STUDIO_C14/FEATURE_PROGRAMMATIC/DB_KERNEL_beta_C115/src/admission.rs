use serde::Deserialize;
use serde_json::Value;
use std::collections::HashSet;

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

impl Admission {
    pub fn scoped(data: &str, instance: &str) -> Result<Self, &'static str> {
        let grants: ProjectGrants =
            serde_json::from_str(data).map_err(|_| "Invalid Project grant file")?;
        let mut tokens = HashSet::new();
        if grants.instance_id != instance
            || grants.grants.is_empty()
            || !grants.grants.iter().all(|grant| {
                eligible_caller(&grant.component)
                    && grant.token.len() >= 32
                    && grant
                        .token
                        .bytes()
                        .all(|c| c.is_ascii_alphanumeric() || c == b'-' || c == b'_')
                    && tokens.insert(&grant.token)
                    && !grant.operations.is_empty()
            })
        {
            return Err("Invalid Project grant binding");
        }
        Ok(Self::Scoped(grants))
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
                caller.is_none()
                    && (matches!(path, "/database/read" | "/database")
                        || token.is_some_and(|value| equal(value.as_bytes(), expected.as_bytes())))
            }
            Self::Scoped(project) => {
                let (Some(caller), Some(token)) = (caller.filter(|id| eligible_caller(id)), token)
                else {
                    return false;
                };
                let Ok(request) = serde_json::from_slice::<Value>(body) else {
                    return false;
                };
                let operation = match path {
                    "/database/read" => "select",
                    "/database/write" => "transaction",
                    "/database/startup-publication" => "startup_publication",
                    "/database/atom-publication" => "atom_publication",
                    "/database/rebuild-publication" => "rebuild_publication",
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
                                    | "run_save"
                            ) =>
                        {
                            operation
                        }
                        _ => return false,
                    },
                    _ => return false,
                };
                // Publication accepts a staged generation. It validates the Project in the staged submission.
                let project_matches = matches!(
                    path,
                    "/database/startup-publication"
                        | "/database/atom-publication"
                        | "/database/rebuild-publication"
                ) || request["instance_id"].as_str()
                    == Some(&project.instance_id);
                project_matches
                    && project.grants.iter().any(|grant| {
                        grant.component == caller
                            && grant.operations.contains(operation)
                            && equal(token.as_bytes(), grant.token.as_bytes())
                    })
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
