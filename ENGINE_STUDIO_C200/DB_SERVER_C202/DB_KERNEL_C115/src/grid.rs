use crate::database::{Connection, Result};
use serde::Deserialize;
use serde_json::{Value, json};

#[derive(Default, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Grid {
    #[serde(default)]
    sort: Vec<Sort>,
    #[serde(default)]
    filters: Vec<Filter>,
    #[serde(default)]
    group_by: Option<Sort>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Sort {
    column: usize,
    direction: Direction,
}

#[derive(Deserialize)]
#[serde(rename_all = "lowercase")]
enum Direction {
    Asc,
    Desc,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Filter {
    column: usize,
    operator: Operator,
    value: String,
}

#[derive(Deserialize)]
#[serde(rename_all = "lowercase")]
enum Operator {
    Contains,
}

impl Grid {
    pub fn empty(&self) -> bool {
        self.sort.is_empty() && self.filters.is_empty() && self.group_by.is_none()
    }

    pub fn validate(&self, width: usize) -> Result<()> {
        let positions = self
            .sort
            .iter()
            .chain(self.group_by.iter())
            .map(|s| s.column)
            .chain(self.filters.iter().map(|f| f.column));
        if positions.into_iter().any(|column| column >= width) {
            return Err("grid column is out of range".into());
        }
        Ok(())
    }

    pub fn page(
        &self,
        conn: &Connection,
        physical_id: &str,
        offset: u64,
        size: u64,
    ) -> Result<(Vec<Vec<Value>>, u64)> {
        let table = format!("workbench_results.query_{physical_id}");
        let ordinal = format!("__workbench_snapshot_{physical_id}");
        let stored = conn.columns(&format!("SELECT * FROM {table} LIMIT 0"))?;
        let column = |n: usize| format!("\"{}\"", stored[n + 1].0.replace('"', "\"\""));
        let mut predicates = Vec::new();
        let mut parameters = Vec::new();
        for filter in &self.filters {
            match filter.operator {
                Operator::Contains => predicates.push(format!(
                    "instr(lower(CAST({} AS VARCHAR)), lower(?)) > 0",
                    column(filter.column)
                )),
            }
            parameters.push(json!(filter.value));
        }
        let source = if predicates.is_empty() {
            format!(" FROM {table}")
        } else {
            format!(" FROM {table} WHERE {}", predicates.join(" AND "))
        };
        let mut order: Vec<_> = self
            .group_by
            .iter()
            .chain(&self.sort)
            .map(|sort| {
                let direction = match sort.direction {
                    Direction::Asc => "ASC",
                    Direction::Desc => "DESC",
                };
                format!("{} {direction} NULLS LAST", column(sort.column))
            })
            .collect();
        order.push(ordinal.clone());
        let grouping = self.group_by.as_ref().map_or_else(String::new, |sort| {
            format!(", count(*) OVER (PARTITION BY {})", column(sort.column))
        });
        let count = conn.read_params(&format!("SELECT count(*){source}"), &parameters)?;
        let count = count[0][0].as_u64().ok_or("Invalid grid count")?;
        let order = order.join(", ");
        let rows = conn.read_workbench(&format!(
            "SELECT * EXCLUDE ({ordinal}){grouping}{source} ORDER BY {order} LIMIT {size} OFFSET {offset}"
        ), &parameters)?;
        Ok((rows, count))
    }

    pub fn groups(&self, rows: &mut [Vec<Value>]) -> Option<Vec<Value>> {
        let column = self.group_by.as_ref()?.column;
        let mut seen = std::collections::BTreeSet::new();
        let mut groups = Vec::new();
        for row in rows {
            let count = row.pop().expect("group count column");
            let value = &row[column];
            if seen.insert(value.to_string()) {
                groups.push(json!({"value": value, "count": count}));
            }
        }
        Some(groups)
    }
}
