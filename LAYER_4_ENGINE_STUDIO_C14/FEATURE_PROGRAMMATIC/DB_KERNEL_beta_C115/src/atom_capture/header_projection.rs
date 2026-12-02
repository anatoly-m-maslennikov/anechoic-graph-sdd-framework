use crate::database::{Connection, Result};
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use unicase::UniCase;

#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd)]
enum Format {
    Boolean,
    BigInt,
    Double,
    Timestamp,
    TimestampTz,
    Date,
    Time,
    Varchar,
    Json,
}

impl Format {
    fn of(value: &Value) -> Option<Self> {
        match value {
            Value::Null => None,
            Value::Bool(_) => Some(Self::Boolean),
            Value::Number(v) if v.is_i64() => Some(Self::BigInt),
            Value::Number(v) if v.is_f64() => Some(Self::Double),
            Value::String(_) => Some(Self::Varchar),
            Value::Object(_) => match tag(value) {
                Some(("datetime", text)) if text.as_str().is_some_and(has_offset) => {
                    Some(Self::TimestampTz)
                }
                Some(("datetime", _)) => Some(Self::Timestamp),
                Some(("date", _)) => Some(Self::Date),
                Some(("time", _)) => Some(Self::Time),
                _ => Some(Self::Json),
            },
            _ => Some(Self::Json),
        }
    }

    fn temporal(self) -> bool {
        matches!(
            self,
            Self::Timestamp | Self::TimestampTz | Self::Date | Self::Time
        )
    }

    fn sql(self) -> &'static str {
        match self {
            Self::Boolean => "BOOLEAN",
            Self::BigInt => "BIGINT",
            Self::Double => "DOUBLE",
            Self::Timestamp => "TIMESTAMP",
            Self::TimestampTz => "TIMESTAMPTZ",
            Self::Date => "DATE",
            Self::Time => "TIME",
            Self::Varchar => "VARCHAR",
            Self::Json => "JSON",
        }
    }
}

fn tag(value: &Value) -> Option<(&str, &Value)> {
    let object = value.as_object()?;
    let [kind, payload] = object.get("@")?.as_array()?.as_slice() else {
        return None;
    };
    (object.len() == 1).then_some((kind.as_str()?, payload))
}

fn has_offset(value: &str) -> bool {
    value
        .get(10..)
        .is_some_and(|part| part.contains(['+', '-']))
}

fn decoded_key(key: &str) -> &str {
    if key.starts_with("@@") {
        &key[1..]
    } else {
        key
    }
}

fn normalize(value: &Value) -> Result<Value> {
    if let Some((kind, payload)) = tag(value) {
        return match kind {
            "datetime" | "date" | "time" if payload.is_string() => Ok(payload.clone()),
            "tuple" if payload.is_array() => normalize(payload),
            _ => Err("Unsupported typed Header value".into()),
        };
    }
    match value {
        Value::Object(object) => object
            .iter()
            .map(|(key, value)| {
                if key.starts_with('@') && !key.starts_with("@@") {
                    return Err("Invalid tagged Header value".into());
                }
                Ok((decoded_key(key).to_owned(), normalize(value)?))
            })
            .collect::<Result<serde_json::Map<String, Value>>>()
            .map(Value::Object),
        Value::Array(values) => values
            .iter()
            .map(normalize)
            .collect::<Result<Vec<_>>>()
            .map(Value::Array),
        _ => Ok(value.clone()),
    }
}

#[derive(Default)]
struct Observed {
    direct: bool,
    formats: BTreeSet<Format>,
}

fn observe(
    header: &serde_json::Map<String, Value>,
    prefix: &mut Vec<String>,
    columns: &mut BTreeMap<Vec<String>, Observed>,
) {
    for (key, value) in header {
        if prefix.is_empty() && key == "relations" {
            continue;
        }
        prefix.push(decoded_key(key).to_owned());
        let fact = columns.entry(prefix.clone()).or_default();
        fact.formats.extend(Format::of(value));
        if prefix.as_slice() == ["context", "container"] {
            fact.direct = true;
        }
        match value.as_object() {
            Some(child) if !child.is_empty() && tag(value).is_none() => {
                observe(child, prefix, columns)
            }
            _ => fact.direct = true,
        }
        prefix.pop();
    }
}

fn column_name(path: &[String]) -> Result<String> {
    let mut parts = vec!["header".to_owned()];
    for part in path {
        let mut output = String::new();
        let mut separator = false;
        for c in UniCase::new(part.as_str()).to_folded_case().chars() {
            if c.is_whitespace() || matches!(c, '-' | '\x1c'..='\x1f') {
                if !separator {
                    output.push('_');
                }
                separator = true;
            } else {
                separator = false;
                if c.is_ascii_lowercase() || c.is_ascii_digit() || c == '_' {
                    output.push(c);
                }
            }
        }
        let output = output.trim_matches('_');
        if output.is_empty() {
            return Err("Header SQL property has no usable name".into());
        }
        parts.push(output.to_owned());
    }
    Ok(parts.join("."))
}

fn inferred(
    observed: BTreeMap<Vec<String>, Observed>,
) -> Result<BTreeMap<String, (Vec<String>, Format)>> {
    let mut columns = BTreeMap::new();
    for (path, values) in observed.into_iter().filter(|(_, values)| values.direct) {
        let format = if values.formats.len() == 1 {
            *values.formats.first().unwrap()
        } else {
            Format::Json
        };
        let name = column_name(&path)?;
        if columns.insert(name.clone(), (path, format)).is_some() {
            return Err(format!("Header SQL column collision: {name}").into());
        }
    }
    Ok(columns)
}

pub(crate) fn identifier(value: &str) -> String {
    format!("\"{}\"", value.replace('"', "\"\""))
}

pub(super) fn literal(value: &str) -> Result<String> {
    if value.contains('\0') {
        return Err("Invalid NUL in Header path".into());
    }
    Ok(format!("'{}'", value.replace('\'', "''")))
}

fn expression(name: &str, path: &[String], format: Format, for_hash: bool) -> Result<String> {
    // JSON Pointer keeps literal dots, quotes and path separators in Header keys.
    let pointer = path
        .iter()
        .map(|segment| format!("/{}", segment.replace('~', "~0").replace('/', "~1")))
        .collect::<String>();
    let pointer = literal(&pointer)?;
    let value = format!("json_extract(header, {pointer})");
    let sql = match format {
        Format::Json => format!("CASE WHEN json_type({value}) <> 'NULL' THEN {value} END"),
        Format::Varchar => format!("json_extract_string(header, {pointer})"),
        Format::Double => format!("CASE WHEN status_group <> 'Archived' THEN {value}::DOUBLE END"),
        kind if kind.temporal() => {
            let source = format!("json_extract_string(header, {pointer})");
            let value = if for_hash {
                source
            } else {
                format!("{source}::{}", format.sql())
            };
            if kind == Format::TimestampTz {
                value
            } else {
                format!("CASE WHEN status_group <> 'Archived' THEN {value} END")
            }
        }
        _ => format!("{value}::{}", format.sql()),
    };
    Ok(format!("{sql} AS {}", identifier(name)))
}

#[derive(Default)]
pub(super) struct Headers {
    observed: BTreeMap<Vec<String>, Observed>,
}

impl Headers {
    pub(super) fn start(conn: &Connection) -> Result<Self> {
        conn.exec(
            "CREATE TEMP TABLE c115_normalized_headers(relative_path VARCHAR PRIMARY KEY, header JSON)",
        )?;
        Ok(Self::default())
    }

    pub(super) fn add(&mut self, conn: &Connection, atoms: &BTreeMap<String, Value>) -> Result<()> {
        let mut modified = Vec::new();
        for (path, atom) in atoms {
            let header = &atom["header_json"];
            observe(
                header.as_object().ok_or("Invalid captured Header")?,
                &mut Vec::new(),
                &mut self.observed,
            );
            let normalized = normalize(header)?;
            if *header != normalized {
                modified.push(json!([path, normalized]));
            }
            if modified.len() == 500 {
                write_normalized(conn, &modified)?;
                modified.clear();
            }
        }
        if !modified.is_empty() {
            write_normalized(conn, &modified)?;
        }
        Ok(())
    }
}

pub(super) fn publish(
    conn: &Connection,
    headers: Headers,
    delta: Option<&BTreeSet<&str>>,
) -> Result<()> {
    let content = super::declared_content::prepare(conn, delta)?;
    let content_names: Vec<&str> = content.as_ref().map_or_else(
        || vec!["content.summary"],
        |names| names.iter().map(String::as_str).collect(),
    );
    let columns = inferred(headers.observed)?;
    let mut temporal_fields = BTreeMap::new();
    let mut header_sql = Vec::new();
    for (index, (name, (path, format))) in columns.iter().enumerate() {
        header_sql.push(expression(name, path, *format, false)?);
        if format.temporal() {
            let alias = format!("__c115_hash_header_{index}");
            header_sql.push(expression(&alias, path, *format, true)?);
            temporal_fields.insert(name.as_str(), alias);
        }
    }
    let mut projection = include_str!("native_rows.sql").to_owned();
    if content.is_some() {
        let start = projection.find("/* C115 CONTENT START */").unwrap();
        let end = projection.find("/* C115 CONTENT END */").unwrap();
        let expressions = content_names
            .iter()
            .map(|name| {
                Ok(format!(
                    "json_extract_string(c115_content_incoming.properties, {}) AS {}, ",
                    literal(&format!("/{name}"))?,
                    identifier(name)
                ))
            })
            .collect::<Result<Vec<_>>>()?
            .concat();
        projection.replace_range(start..end, &expressions);
        projection = projection.replace(
            "/* C115 CONTENT JOIN */",
            "JOIN c115_content_incoming ON summaries.relative_path=c115_content_incoming.path",
        );
    }
    conn.exec(
        &projection.replace(
            "/* C115 HEADER */",
            &header_sql
                .iter()
                .map(|expression| format!("{expression},\n    "))
                .collect::<String>(),
        ),
    )?;

    let old = conn.read_in_transaction(
        "SELECT table_schema, table_type FROM information_schema.tables
         WHERE table_catalog = current_database() AND table_name='atoms'
           AND table_schema IN ('main', 'mrt') ORDER BY table_schema",
    )?;
    conn.exec("DROP VIEW IF EXISTS mrt.tickets")?;
    for row in old {
        match (row[0].as_str(), row[1].as_str()) {
            (Some("main"), Some("VIEW")) => conn.exec("DROP VIEW main.atoms")?,
            (Some("main"), Some("BASE TABLE")) => conn.exec("DROP TABLE main.atoms")?,
            (Some("mrt"), Some("VIEW")) => conn.exec("DROP VIEW mrt.atoms")?,
            (Some("mrt"), Some("BASE TABLE")) => conn.exec("DROP TABLE mrt.atoms")?,
            _ => return Err("Invalid Atom projection role layout".into()),
        }
    }

    conn.exec(
        "CREATE SCHEMA IF NOT EXISTS int;
         DROP TABLE IF EXISTS int.atom_projection_carriers;
         CREATE TABLE int.atom_projection_carriers (
           carrier_key VARCHAR PRIMARY KEY, relative_path VARCHAR NOT NULL, filename VARCHAR NOT NULL,
           reference VARCHAR, hash VARCHAR NOT NULL, UNIQUE (relative_path, filename))",
    )?;
    let fields: Vec<_> = ["relative_path", "filename", "status_group", "reference"]
        .into_iter()
        .chain(columns.keys().map(String::as_str))
        .chain(content_names.iter().copied())
        .chain(["header.relations"])
        .collect();
    let mut sorted = fields.clone();
    sorted.sort_unstable();
    let canonical = sorted
        .iter()
        .map(|name| {
            let field = temporal_fields.get(name).map_or(*name, String::as_str);
            Ok(format!("{}, {}", literal(name)?, identifier(field)))
        })
        .collect::<Result<Vec<_>>>()?
        .join(", ");
    let key = "sha256(relative_path || chr(0) || filename)";
    conn.exec(&format!(
        "INSERT INTO int.atom_projection_carriers SELECT {key}, relative_path, filename, reference,
             sha256(json_object({canonical})::VARCHAR) FROM c115_projected_atoms"
    ))?;

    let mut ddl = vec!["status_group VARCHAR NOT NULL".to_owned()];
    ddl.extend(
        columns
            .iter()
            .map(|(name, (_, format))| format!("{} {}", identifier(name), format.sql())),
    );
    ddl.extend(
        content_names
            .iter()
            .map(|name| format!("{} VARCHAR", identifier(name))),
    );
    ddl.push("\"header.relations\" JSON NOT NULL".into());
    conn.exec(&format!(
        "CREATE TABLE mrt.atoms (carrier_key VARCHAR PRIMARY KEY, {})",
        ddl.join(", ")
    ))?;
    let carrier_fields = ["relative_path", "filename", "reference", "hash"];
    let domain = fields
        .iter()
        .filter(|field| !carrier_fields.contains(field))
        .map(|name| identifier(name))
        .collect::<Vec<_>>()
        .join(", ");
    let legacy = fields
        .into_iter()
        .chain(["hash"])
        .map(|name| {
            format!(
                "{}.{}",
                if carrier_fields.contains(&name) {
                    "c"
                } else {
                    "a"
                },
                identifier(name)
            )
        })
        .collect::<Vec<_>>()
        .join(", ");
    conn.exec(&format!(
        "INSERT INTO mrt.atoms SELECT {key}, {domain} FROM c115_projected_atoms;
         DROP VIEW c115_projected_atoms;
         DROP TABLE c115_normalized_headers;
         CREATE VIEW main.atoms AS SELECT {legacy} FROM mrt.atoms a
             JOIN int.atom_projection_carriers c USING (carrier_key);
         CREATE VIEW mrt.tickets AS SELECT a.* FROM mrt.atoms a JOIN int.atom_projection_carriers c USING(carrier_key)
             WHERE regexp_full_match(c.reference, '[A-Z][A-Z0-9]*-T-[0-9]+(@[0-9]+(-draft)?)?')"
    ))?;
    if content.is_some() {
        conn.exec("DROP TABLE c115_content_incoming")?;
    }
    Ok(())
}

fn write_normalized(conn: &Connection, rows: &[Value]) -> Result<()> {
    conn.execute_write(
        "INSERT INTO c115_normalized_headers SELECT r->>0, r->1 FROM unnest(?::JSON[]) t(r)",
        &[json!(serde_json::to_string(rows)?)],
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    fn observed(rows: &[Value]) -> BTreeMap<Vec<String>, Observed> {
        let mut result = BTreeMap::new();
        for row in rows {
            observe(
                row["header_json"].as_object().unwrap(),
                &mut Vec::new(),
                &mut result,
            );
        }
        result
    }

    #[test]
    fn infer_types_direct_paths_and_normalized_collisions() {
        let rows = [
            json!({"header_json":{"context":{"container":{"component":"C00"}},"State":{"Enabled":true},"Straße":1,
                 "relations":{"X":[]}, "mixed":1, "empty":null, "tree":{"leaf":"v"}}}),
            json!({"header_json":{"mixed":"v","tree":{}}}),
        ];
        let schema = inferred(observed(&rows)).unwrap();
        assert_eq!(schema["header.context.container"].1, Format::Json);
        assert_eq!(schema["header.state.enabled"].1, Format::Boolean);
        assert_eq!(schema["header.strasse"].1, Format::BigInt);
        assert_eq!(schema["header.mixed"].1, Format::Json);
        assert_eq!(schema["header.empty"].1, Format::Json);
        assert_eq!(schema["header.tree"].1, Format::Json);
        assert!(!schema.contains_key("header.relations.x"));
        assert!(inferred(observed(&[json!({"header_json":{"A-B":1, "a b":true}})])).is_err());
    }
}
