use crate::database::Result;
use serde_json::{Value, json};
use std::{
    fs::{self, DirBuilder, OpenOptions},
    io::{BufWriter, Write},
    os::unix::fs::{DirBuilderExt, MetadataExt, OpenOptionsExt},
    path::{Path, PathBuf},
};

const DIRECTORY: &str = ".anechoic_tmp/workbench/query_results";
const INLINE_LIMIT: usize = 4 * 1024;

pub fn valid(mode: &str, format: &str) -> bool {
    matches!(mode, "inline" | "auto" | "file") && matches!(format, "json_matrix" | "csv" | "toon")
}

fn csv_row(stream: &mut impl Write, row: &[Value]) -> Result<()> {
    for (index, value) in row.iter().enumerate() {
        if index != 0 {
            stream.write_all(b",")?;
        }
        let text = match value {
            Value::Null => continue,
            Value::String(text) => text.clone(),
            Value::Bool(true) => "True".into(),
            Value::Bool(false) => "False".into(),
            value => serde_json::to_string(value)?,
        };
        write!(stream, "\"{}\"", text.replace('"', "\"\""))?;
    }
    stream.write_all(b"\r\n")?;
    Ok(())
}

fn directory(root: &Path) -> Result<PathBuf> {
    let mut directory = root.to_owned();
    for component in Path::new(DIRECTORY) {
        directory.push(component);
        match DirBuilder::new().mode(0o700).create(&directory) {
            Ok(()) => {}
            Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {}
            Err(e) => return Err(e.into()),
        }
        let metadata = fs::symlink_metadata(&directory)?;
        if !metadata.is_dir()
            || metadata.mode() & 0o077 != 0
            || metadata.uid() != unsafe { crate::getuid() }
        {
            return Err("Result export directory is not private".into());
        }
    }
    Ok(directory)
}

pub fn deliver(
    root: Option<&Path>,
    mut page: Value,
    mode: &str,
    format: &str,
    full: Option<impl FnMut(u64, u64) -> Result<Value>>,
) -> Value {
    page.as_object_mut().unwrap().remove("sql");
    let full_result = full.is_some();
    let auto_inline = mode == "auto" && (!full_result || page["has_more"] == false);
    if mode == "inline" && format != "csv" {
        return page;
    }
    if auto_inline && format == "json_matrix" && page.to_string().len() <= INLINE_LIMIT {
        return page;
    }
    let exported = (|| -> Result<()> {
        let names: Vec<_> = page["columns"]
            .as_array()
            .ok_or("Missing columns")?
            .iter()
            .map(|c| c["name"].clone())
            .collect();
        if format == "csv" && (mode == "inline" || auto_inline) {
            let mut csv = Vec::new();
            csv_row(&mut csv, &names)?;
            for row in page["rows"].as_array().ok_or("Missing rows")? {
                csv_row(&mut csv, row.as_array().ok_or("Invalid row")?)?;
            }
            if mode == "inline" || csv.len() <= INLINE_LIMIT {
                page.as_object_mut().unwrap().remove("rows");
                page["csv"] = json!(String::from_utf8(csv)?);
                return Ok(());
            }
        }
        let root = root.ok_or("Result export directory is unavailable")?;
        page["result_file"] = file(root, &page, &names, format, full)?;
        page.as_object_mut().unwrap().remove("rows");
        Ok(())
    })();
    if let Err(error) = exported {
        page.as_object_mut().unwrap().remove("rows");
        page["outcome"] = json!("partial");
        page["export_error"] = json!(error.to_string());
    }
    page
}

fn file(
    root: &Path,
    page: &Value,
    names: &[Value],
    format: &str,
    mut full: Option<impl FnMut(u64, u64) -> Result<Value>>,
) -> Result<Value> {
    let extension = match format {
        "json_matrix" => "json",
        "csv" => "csv",
        "toon" => "toon",
        _ => return Err("unsupported result format".into()),
    };
    let name = format!("{}.{}", uuid::Uuid::now_v7(), extension);
    let path = directory(root)?.join(&name);
    let output = OpenOptions::new()
        .write(true)
        .create_new(true)
        .mode(0o600)
        .open(&path)?;
    let exported = (|| -> Result<u64> {
        let mut output = BufWriter::new(output);
        let expected = if full.is_some() {
            page["row_count"]
                .as_u64()
                .ok_or("Missing export row count")?
        } else {
            page["rows"].as_array().ok_or("Missing export rows")?.len() as u64
        };
        match format {
            "csv" => csv_row(&mut output, names)?,
            "toon" => {
                crate::toon::row(&mut output, "columns", names)?;
                if expected == 0 {
                    output.write_all(b"\nrows: []")?;
                } else {
                    write!(output, "\nrows[{expected}]:")?;
                }
            }
            _ => {
                output.write_all(b"{\"columns\":")?;
                serde_json::to_writer(&mut output, names)?;
                output.write_all(b",\"rows\":[")?;
            }
        }
        let mut count = 0;
        let mut append = |rows: &Value| -> Result<()> {
            let rows = rows.as_array().ok_or("Missing export rows")?;
            for row in rows {
                if format == "csv" {
                    csv_row(&mut output, row.as_array().ok_or("Invalid export row")?)?;
                } else if format == "toon" {
                    crate::toon::row(
                        &mut output,
                        "\n  - ",
                        row.as_array().ok_or("Invalid export row")?,
                    )?;
                } else {
                    if count != 0 {
                        output.write_all(b",")?;
                    }
                    serde_json::to_writer(&mut output, row)?;
                }
                count += 1;
            }
            Ok(())
        };
        if let Some(ref mut read) = full {
            let expected = page["row_count"]
                .as_u64()
                .ok_or("Missing export row count")?;
            let mut offset = 0;
            while offset < expected {
                // Keep each page inside the SQL response budget even when the file is large.
                let chunk = read(offset, 100)?;
                let rows = &chunk["rows"];
                let len = rows.as_array().ok_or("Missing export rows")?.len() as u64;
                if len == 0 || offset + len > expected {
                    return Err("Incomplete export".into());
                }
                append(rows)?;
                offset += len;
            }
        } else {
            append(&page["rows"])?;
        }
        if format == "json_matrix" {
            output.write_all(b"]}")?;
        }
        output.flush()?;
        Ok(count)
    })();
    let count = match exported {
        Ok(count) => count,
        Err(err) => {
            let _ = fs::remove_file(path);
            return Err(err);
        }
    };
    Ok(json!({
        "path": format!("{DIRECTORY}/{name}"), "format": format, "row_count": count,
        "column_count": names.len(),
        "offset": if full.is_some() { json!(0) } else { page["offset"].clone() },
        "has_more": if full.is_some() { json!(false) } else { page["has_more"].clone() },
    }))
}
