use std::collections::BTreeMap;

use super::yaml_scalar::{Issue, Scalar};

#[derive(PartialEq)]
pub(super) enum Value {
    Scalar(Scalar),
    Mapping(BTreeMap<String, Value>),
    Other,
}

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

    pub(super) fn mapping(&self) -> Option<&BTreeMap<String, Value>> {
        match self {
            Self::Mapping(values) => Some(values),
            _ => None,
        }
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
