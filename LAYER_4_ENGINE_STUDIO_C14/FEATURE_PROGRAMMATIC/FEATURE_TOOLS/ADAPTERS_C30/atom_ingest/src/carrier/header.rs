use std::collections::{BTreeMap, BTreeSet};

#[cfg(feature = "staging")]
use num_bigint::Sign;

#[cfg(feature = "staging")]
use super::scalar::Issue;
use super::scalar::Scalar;

#[derive(PartialEq)]
pub(super) enum Value {
    Scalar(Scalar),
    Mapping(BTreeMap<String, Value>),
    Sequence(Vec<Value>),
    Pairs(Vec<(Value, Value)>),
    Set(BTreeSet<String>),
}

#[cfg(feature = "staging")]
impl Value {
    pub(super) fn get(&self, key: &str) -> Option<&Self> {
        match self {
            Self::Mapping(values) => values.get(key),
            _ => None,
        }
    }

    pub(super) fn text(&self) -> Option<&str> {
        match self {
            Self::Scalar(Scalar::Text(value)) => Some(value),
            _ => None,
        }
    }

    pub(super) fn integer(&self) -> Option<i64> {
        match self {
            Self::Scalar(Scalar::Integer(value)) => Some(*value),
            _ => None,
        }
    }

    pub(super) fn positive_integer(&self) -> bool {
        match self {
            Self::Scalar(Scalar::Integer(value)) => *value > 0,
            Self::Scalar(Scalar::LargeInteger(value)) => {
                value.sign() == Sign::Plus
            }
            _ => false,
        }
    }

    pub(super) fn mapping(&self) -> Option<&BTreeMap<String, Value>> {
        match self {
            Self::Mapping(values) => Some(values),
            _ => None,
        }
    }

    pub(super) fn check_groups(&self) -> Result<(), Issue> {
        for key in ["identity", "context", "relations", "state", "destination"]
        {
            if self.get(key).is_some_and(|value| value.mapping().is_none()) {
                return Err("CARRIER_ALIAS_CONFLICT");
            }
        }
        if let Some(context) = self.get("context") {
            for key in ["concern", "plan"] {
                if context
                    .get(key)
                    .is_some_and(|value| value.mapping().is_none())
                {
                    return Err("CARRIER_ALIAS_CONFLICT");
                }
            }
        }
        self.check_aliases()
    }

    fn check_aliases(&self) -> Result<(), Issue> {
        let identity = self.identity()?;
        let context = self.get("context");
        let child = |name| context.and_then(|context| context.get(name));
        let role = alias([
            child("role"),
            self.get("role"),
            self.get("content_role"),
        ])?;
        let role = role.and_then(Self::text).or_else(|| {
            match identity.and_then(|id| id.split('-').nth(1)) {
                Some("C") => Some("Concern"),
                Some("P") => Some("Plan"),
                _ => None,
            }
        });
        alias([child("form"), self.get("form"), self.get("type")])?;
        for (group, names) in [
            ("identity", &["ref_id"][..]),
            ("context", &["container", "label", "tier"][..]),
            ("state", &["status", "version", "updated_at"][..]),
        ] {
            for key in names {
                self.grouped(group, key)?;
            }
        }
        alias([self.get("destination"), self.get("carrier_destination")])?;
        if matches!(role, Some("Concern" | "concern")) {
            alias([
                child("concern").and_then(|v| v.get("priority")),
                self.get("priority"),
            ])?;
        }
        let plan = if matches!(role, Some("Plan" | "plan")) {
            child("plan")
        } else {
            None
        };
        alias([
            plan.and_then(|v| v.get("work_sequence_number")),
            self.get("work_sequence_number"),
        ])?;
        alias([
            plan.and_then(|v| v.get("ai_agent_confidence_threshold")),
            self.get("ai_agent_confidence_threshold"),
            self.get("autonomous_confidence_threshold"),
        ])?;
        let topics = self.grouped("context", "topics")?;
        let subjects = self.get("subjects");
        if topics.is_some_and(|value| value.mapping().is_some())
            && subjects.is_some_and(|value| value.mapping().is_none())
        {
            return Err("CARRIER_ALIAS_CONFLICT");
        }
        for (topic, first, second) in [
            ("main_subject", "active", "governs"),
            ("dependencies", "passive", "depends_on"),
        ] {
            alias([
                topics.and_then(|value| value.get(topic)),
                subjects.and_then(|value| value.get(first)),
                subjects.and_then(|value| value.get(second)),
            ])?;
        }
        Ok(())
    }

    pub(super) fn is_datetime(&self) -> bool {
        matches!(self, Self::Scalar(value) if value.is_datetime())
    }

    pub(super) fn grouped(
        &self,
        group: &str,
        key: &str,
    ) -> Result<Option<&Self>, Issue> {
        alias([self.get(group).and_then(|v| v.get(key)), self.get(key)])
    }

    pub(super) fn identity(&self) -> Result<Option<&str>, Issue> {
        let identity = self.get("identity");
        Ok(alias([
            identity.and_then(|v| v.get("id")),
            identity.and_then(|v| v.get("atom_id")),
            self.get("atom_id"),
        ])?
        .and_then(Self::text))
    }
}

#[cfg(feature = "staging")]
fn alias<'a>(
    values: impl IntoIterator<Item = Option<&'a Value>>,
) -> Result<Option<&'a Value>, Issue> {
    let mut values = values.into_iter().flatten();
    let first = values.next();
    if values.any(|value| Some(value) != first) {
        return Err("CARRIER_ALIAS_CONFLICT");
    }
    Ok(first)
}
