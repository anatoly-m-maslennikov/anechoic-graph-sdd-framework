use serde::Deserialize;
use serde_json::Value;
use std::{collections::HashSet, path::Path};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Grant {
    component: String,
    token: String,
    operations: HashSet<String>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct ProjectGrants {
    instance_id: String,
    grants: Vec<Grant>,
    framework_path: Option<std::path::PathBuf>,
}
pub struct Admission(ProjectGrants);
impl Admission {
    pub(crate) fn query_only(
        data: &str,
        instance: &str,
        _socket: &Path,
    ) -> Result<Self, &'static str> {
        Self::parse(data, instance, false)
    }

    pub(crate) fn live_project(data: &str, instance: &str) -> Result<Self, &'static str> {
        Self::parse(data, instance, true)
    }

    fn parse(data: &str, instance: &str, live: bool) -> Result<Self, &'static str> {
        let project: ProjectGrants =
            serde_json::from_str(data).map_err(|_| "Invalid Project grant file")?;
        let mut tokens = HashSet::new();
        if project.instance_id != instance
            || project.grants.is_empty()
            || (!live && project.framework_path.is_some())
            || !project.grants.iter().all(|g| {
                g.token.len() >= 32
                    && g.token
                        .bytes()
                        .all(|c| c.is_ascii_alphanumeric() || c == b'-' || c == b'_')
                    && tokens.insert(&g.token)
                    && !g.operations.is_empty()
                    && match g.component.as_str() {
                        "C59" => {
                            live && g.operations.len() == 1
                                && (g.operations.contains("execute")
                                    || g.operations.contains("session"))
                        }
                        "C45" if g.operations.contains("execute") => {
                            live && g.operations.len() == 1
                        }
                        "C45" => g.operations.iter().all(|op| {
                            matches!(
                                op.as_str(),
                                "check" | "run" | "page" | "pin" | "unpin" | "drop"
                            )
                        }),
                        "C111" => g.operations.len() == 1 && g.operations.contains("select"),
                        _ => false,
                    }
            })
        {
            return Err("Invalid database grants");
        }
        Ok(Self(project))
    }
    pub(crate) fn framework_path(&self) -> Option<&Path> {
        self.0.framework_path.as_deref()
    }

    pub fn permits(
        &self,
        path: &str,
        caller: Option<&str>,
        authorization: Option<&str>,
        body: &[u8],
    ) -> bool {
        let (Some(caller), Some(token)) = (
            caller,
            authorization.and_then(|v| v.strip_prefix("Bearer ")),
        ) else {
            return false;
        };
        let Ok(request) = serde_json::from_slice::<Value>(body) else {
            return false;
        };
        if request["instance_id"].as_str() != Some(&self.0.instance_id) {
            return false;
        }
        let operation = match path {
            "/database/write" if matches!(caller, "C45" | "C59") => "execute",
            "/database/session" if caller == "C59" => "session",
            "/database/lifecycle-catalog" | "/database/lifecycle-atom-path" if caller == "C111" => {
                "select"
            }
            "/database" if caller == "C45" => match request["operation"].as_str() {
                Some("run") if request["kwargs"]["save"].as_bool() == Some(true) => return false,
                Some(op @ ("check" | "run" | "page" | "pin" | "unpin" | "drop")) => op,
                _ => return false,
            },
            _ => return false,
        };
        self.0.grants.iter().any(|g| {
            g.component == caller
                && g.operations.contains(operation)
                && equal(token.as_bytes(), g.token.as_bytes())
        })
    }
}
fn equal(a: &[u8], b: &[u8]) -> bool {
    let mut diff = a.len() ^ b.len();
    for i in 0..a.len().max(b.len()) {
        diff |= (a.get(i).copied().unwrap_or(0) ^ b.get(i).copied().unwrap_or(0)) as usize;
    }
    diff == 0
}
