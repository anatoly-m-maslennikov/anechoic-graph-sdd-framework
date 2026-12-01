mod bindings;
#[cfg(test)]
mod checks;
#[path = "dependencies/dependencies__shared.rs"]
mod dependencies;
mod facts;
mod inputs;
mod staging;

use std::{
    env, fs,
    io::{self, BufRead, Read},
    path::Path,
};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
const MAX_PATH_RECORD: u64 = 64 * 1024;

fn main() -> Result<()> {
    let mut args = env::args_os().skip(1);
    let usage = "usage: anechoic-graph-source-capture PROJECT OUTPUT.duckdb";
    let root = args.next().ok_or(usage)?;
    let output = args.next().ok_or(usage)?;
    if args.next().is_some()
        || !fs::symlink_metadata(&output)
            .is_err_and(|error| error.kind() == io::ErrorKind::NotFound)
    {
        return Err(usage.into());
    }
    let root = inputs::open_root(Path::new(&root))?;
    let config = duckdb::Config::default().threads(1)?.max_memory("128MB")?;
    let mut connection = duckdb::Connection::open_with_flags(&output, config)?;
    let tx = connection.transaction()?;
    let mut parser = dependencies::Parser::default();
    {
        let mut stage = staging::Batch::new(&tx)?;
        let mut input = io::stdin().lock();
        let mut line = Vec::new();
        while (&mut input)
            .take(MAX_PATH_RECORD)
            .read_until(b'\n', &mut line)?
            > 0
        {
            if !line.ends_with(b"\n") {
                return Err("invalid graph source path record".into());
            }
            let request: serde_json::Value = serde_json::from_slice(&line)?;
            let (relative, language) = match &request {
                serde_json::Value::String(path) => (path.as_str(), "python"),
                serde_json::Value::Array(parts) => {
                    let [path, language] = parts.as_slice() else {
                        return Err("invalid graph source path record".into());
                    };
                    (
                        path.as_str().ok_or("invalid graph source path")?,
                        language.as_str().ok_or("invalid graph language")?,
                    )
                }
                _ => return Err("invalid graph source path record".into()),
            };
            if let Ok(source) = inputs::read(&root, Path::new(relative)) {
                if language == "python" {
                    if let Some(facts) = facts::extract(&source) {
                        stage.append(
                            relative,
                            "parsed",
                            facts,
                            source.as_bytes(),
                        )?;
                    }
                } else if let Some((status, facts)) =
                    parser.extract(language, &source)?
                {
                    stage.append(
                        relative,
                        status,
                        facts,
                        source.as_bytes(),
                    )?;
                }
            }
            line.clear();
        }
        stage.flush()?;
    }
    tx.commit()?;
    Ok(())
}
