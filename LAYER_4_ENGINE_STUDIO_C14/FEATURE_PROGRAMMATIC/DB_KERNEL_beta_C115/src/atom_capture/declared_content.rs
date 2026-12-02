use crate::database::{Connection, Result};
use serde::Deserialize;
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};

pub(crate) const MAX_ROW_BYTES: usize = 4 * 1024 * 1024;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Content {
    asset: Asset,
    shape: (Vec<(Vec<String>, String)>, BTreeSet<RuleShape>),
}

#[derive(Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
struct Asset {
    version: u16,
    content_columns: Vec<Column>,
    content_declaration_sources: Vec<Source>,
}

#[derive(Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
struct Column {
    path: Vec<String>,
    name: String,
    format: String,
    rules: Vec<Rule>,
}

#[derive(Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
struct Rule {
    roles: Option<Vec<String>>,
    forms: Option<Vec<String>>,
    source: Source,
    provenance: Vec<Source>,
}

#[derive(Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
struct Source {
    reference: Option<String>,
    version: Option<u64>,
    source_path: Option<String>,
}

type Selector = (bool, Vec<String>);
type RuleShape = (Vec<String>, Selector, Selector, bool, bool);

fn key(part: &str) -> bool {
    !part.is_empty()
        && !part.starts_with('_')
        && !part.ends_with('_')
        && !part.contains("__")
        && part.chars().all(|c| c.is_alphanumeric() || c == '_')
        && unicase::UniCase::new(part).to_folded_case() == part
}

fn selector(values: &Option<Vec<String>>) -> Selector {
    (values.is_none(), values.clone().unwrap_or_default())
}

impl Content {
    pub(crate) fn check(&self) -> Result<()> {
        let columns = &self.asset.content_columns;
        if self.asset.version != 1
            || columns.len() > 512
            || columns.windows(2).any(|pair| pair[0].name >= pair[1].name)
            || self
                .shape
                .0
                .iter()
                .map(|(path, name)| (path, name))
                .ne(columns.iter().map(|c| (&c.path, &c.name)))
        {
            return Err("Invalid declared Content schema".into());
        }
        for column in columns {
            if column.path.is_empty()
                || !column.path.iter().all(|part| key(part))
                || column.name != format!("content.{}", column.path.join("."))
                || column.name.len() > 512
                || column.format != "VARCHAR"
                || column.rules.is_empty()
                || column.rules.iter().any(|rule| {
                    !self.shape.1.contains(&(
                        column.path.clone(),
                        selector(&rule.roles),
                        selector(&rule.forms),
                        true,
                        false,
                    ))
                })
            {
                return Err("Invalid declared Content column".into());
            }
        }
        if self
            .shape
            .1
            .iter()
            .any(|(path, roles, forms, value, prohibited)| {
                path.is_empty()
                    || !path
                        .iter()
                        .all(|part| key(part) || matches!(part.as_str(), "*" | "**"))
                    || [roles, forms].into_iter().any(|(unrestricted, labels)| {
                        (*unrestricted && !labels.is_empty())
                            || labels.windows(2).any(|pair| pair[0] >= pair[1])
                            || labels
                                .iter()
                                .any(|label| label.is_empty() || label.contains('\0'))
                    })
                    || (*value
                        && !*prohibited
                        && path.iter().all(|part| key(part))
                        && !columns.iter().any(|column| {
                            column.path == *path
                                && column.rules.iter().any(|rule| {
                                    selector(&rule.roles) == *roles
                                        && selector(&rule.forms) == *forms
                                })
                        }))
            })
        {
            return Err("Invalid declared Content validation shape".into());
        }
        Ok(())
    }

    pub(crate) fn stage(&self, conn: &Connection) -> Result<()> {
        conn.exec(
            "CREATE TEMP TABLE c115_content_incoming(path VARCHAR PRIMARY KEY, sha256 VARCHAR, properties JSON);
             CREATE TEMP TABLE c115_content_asset(shape JSON, asset JSON, names VARCHAR[])",
        )?;
        conn.execute_write(
            "INSERT INTO c115_content_asset VALUES (?::JSON, ?::JSON, ?::JSON::VARCHAR[])",
            &[
                json!(serde_json::to_string(&self.shape)?),
                json!(serde_json::to_string(&self.asset)?),
                json!(serde_json::to_string(
                    &self
                        .asset
                        .content_columns
                        .iter()
                        .map(|c| &c.name)
                        .collect::<Vec<_>>()
                )?),
            ],
        )
    }

    pub(crate) fn row(&self, frame: &[u8]) -> Result<Value> {
        let (_, (directory, filename, digest, Properties(values))) =
            serde_json::from_slice::<(String, WireRow)>(frame)?;
        super::validate_path(&directory, true)?;
        super::validate_path(&filename, false)?;
        if filename.contains('/')
            || !super::valid_digest(&digest)
            || values
                .keys()
                .ne(self.asset.content_columns.iter().map(|column| &column.name))
            || values.values().flatten().any(|text| text.contains('\0'))
        {
            return Err("Invalid declared Content carrier values".into());
        }
        let path = if directory == "." {
            filename
        } else {
            format!("{directory}/{filename}")
        };
        Ok(json!([path, digest, values]))
    }
}

type WireRow = (String, String, String, Properties);

struct Properties(BTreeMap<String, Option<String>>);

impl<'de> Deserialize<'de> for Properties {
    fn deserialize<D: serde::Deserializer<'de>>(input: D) -> std::result::Result<Self, D::Error> {
        struct Visitor;
        impl<'de> serde::de::Visitor<'de> for Visitor {
            type Value = Properties;

            fn expecting(&self, out: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
                out.write_str("declared Content properties with unique names")
            }

            fn visit_map<M: serde::de::MapAccess<'de>>(
                self,
                mut entries: M,
            ) -> std::result::Result<Self::Value, M::Error> {
                let mut properties = BTreeMap::new();
                while let Some((name, value)) = entries.next_entry()? {
                    if properties.insert(name, value).is_some() {
                        return Err(serde::de::Error::custom(
                            "Duplicate declared Content property",
                        ));
                    }
                }
                Ok(Properties(properties))
            }
        }
        input.deserialize_map(Visitor)
    }
}

pub(crate) fn write_rows(conn: &Connection, rows: &[Value]) -> Result<()> {
    if rows.is_empty() {
        return Ok(());
    }
    conn.execute_write(
        "INSERT INTO c115_content_incoming
         SELECT r->>0, r->>1, r->2 FROM unnest(?::JSON[]) t(r)",
        &[json!(serde_json::to_string(rows)?)],
    )
}

pub(super) fn prepare(
    conn: &Connection,
    delta: Option<&BTreeSet<&str>>,
) -> Result<Option<Vec<String>>> {
    if conn
        .read_in_transaction(
            "SELECT 1 FROM information_schema.tables
         WHERE table_catalog='temp' AND table_name='c115_content_asset'",
        )?
        .is_empty()
    {
        return Ok(None);
    }
    conn.exec(
        "CREATE TABLE IF NOT EXISTS ops.c115_content_schema(shape JSON, asset JSON, names VARCHAR[])",
    )?;
    let rows =
        conn.read_in_transaction("SELECT to_json(names)::VARCHAR FROM c115_content_asset")?;
    let names: Vec<String> =
        serde_json::from_str(rows[0][0].as_str().ok_or("Invalid Content columns")?)?;
    let paths = json!(serde_json::to_string(&delta)?);
    let coverage = "EXISTS (SELECT 1 FROM unnest(?::JSON::VARCHAR[]) t(scope)
                              WHERE s.relative_path=scope OR starts_with(s.relative_path, scope || '/'))";
    let affected = if delta.is_some() { coverage } else { "true" };
    let sql = format!(
        "WITH expected AS (
             SELECT s.relative_path AS path, c.sha256 FROM stg.atoms s JOIN src.atom_carriers c USING(relative_path)
             WHERE s.admitted AND {affected}
         )
         SELECT 1 FROM expected e FULL JOIN c115_content_incoming i USING(path)
         WHERE e.sha256 IS DISTINCT FROM i.sha256 LIMIT 1"
    );
    let args: &[Value] = if delta.is_some() {
        std::slice::from_ref(&paths)
    } else {
        &[]
    };
    if !conn.read_params_in_transaction(&sql, args)?.is_empty() {
        return Err(
            "Declared Content coverage or source digest differs from the admitted capture".into(),
        );
    }
    if delta.is_some() {
        if conn
            .read_in_transaction(
                "SELECT 1 FROM ops.c115_content_schema p JOIN c115_content_asset n
             ON p.shape::VARCHAR=n.shape::VARCHAR",
            )?
            .is_empty()
        {
            return Err("Declared Content shape changed; a complete capture is required".into());
        }
        let fields = names
            .iter()
            .map(|name| {
                Ok(format!(
                    "{}, a.{}",
                    super::header_projection::literal(name)?,
                    super::header_projection::identifier(name)
                ))
            })
            .collect::<Result<Vec<_>>>()?
            .join(", ");
        conn.execute_write(
            &format!(
                "INSERT INTO c115_content_incoming
                 SELECT s.relative_path, c.sha256, json_object({fields}) FROM stg.atoms s
                 JOIN src.atom_carriers c USING(relative_path)
                 JOIN main.atoms a ON s.relative_path=CASE WHEN a.relative_path='.' THEN a.filename
                     ELSE a.relative_path || '/' || a.filename END
                 WHERE s.admitted AND NOT {coverage}"
            ),
            &[paths],
        )?;
    }
    conn.exec(
        "DELETE FROM ops.c115_content_schema;
         INSERT INTO ops.c115_content_schema SELECT * FROM c115_content_asset;
         DROP TABLE c115_content_asset",
    )?;
    Ok(Some(names))
}
