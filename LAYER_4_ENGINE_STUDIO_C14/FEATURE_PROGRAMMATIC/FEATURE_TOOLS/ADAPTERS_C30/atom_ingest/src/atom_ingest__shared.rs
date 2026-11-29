#[path = "capture/capture__shared.rs"]
mod capture;
#[path = "carrier/carrier__shared.rs"]
mod carrier;
#[cfg(test)]
mod layout;
#[path = "manifest/manifest__shared.rs"]
mod manifest;
#[cfg(test)]
#[path = "parser__tests/parser_tests__shared.rs"]
mod parser_tests;
#[path = "staging/staging__shared.rs"]
mod staging;
#[path = "watcher/watcher__shared.rs"]
mod watcher;

use std::{
    env, fs,
    path::{Path, PathBuf},
};

use capture::Capture;
use duckdb::Connection;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

fn output(root: &Path, requested: &Path, resume: bool) -> Result<PathBuf> {
    let name = requested
        .file_name()
        .ok_or("output directory needs a name")?;
    let parent = requested
        .parent()
        .filter(|path| !path.as_os_str().is_empty())
        .unwrap_or_else(|| Path::new("."))
        .canonicalize()?;
    let directory = parent.join(name);
    if directory.starts_with(root) {
        return Err(
            "output directory must be outside the watched Project".into()
        );
    }
    let directory = if resume {
        if !directory.symlink_metadata()?.is_dir() {
            return Err("resume requires an existing staging database".into());
        }
        let directory = directory.canonicalize()?;
        if directory.starts_with(root) {
            return Err(
                "output directory must be outside the watched Project".into(),
            );
        }
        if !directory
            .join("capture.duckdb")
            .symlink_metadata()?
            .is_file()
        {
            return Err("resume requires an existing staging database".into());
        }
        directory
    } else {
        fs::create_dir(&directory)?;
        directory
    };
    Ok(directory.join("capture.duckdb"))
}

fn main() -> Result<()> {
    let usage = concat!(
        "usage: anechoic-atom-ingest ",
        "PROJECT MANIFEST OUTPUT_DIR [--watch] [--skip-archives] [--resume]",
    );
    let mut arguments = env::args_os().skip(1);
    let root = PathBuf::from(arguments.next().ok_or(usage)?);
    let manifest = PathBuf::from(arguments.next().ok_or(usage)?);
    let destination = PathBuf::from(arguments.next().ok_or(usage)?);
    let mut follow = false;
    let mut load_archives = true;
    let mut resume = false;
    for flag in arguments {
        if flag == "--watch" && !follow {
            follow = true;
        } else if flag == "--skip-archives" && load_archives {
            load_archives = false;
        } else if flag == "--resume" && !resume {
            resume = true;
        } else {
            return Err(usage.into());
        }
    }
    let capture = Capture::new(&root, &manifest, load_archives)?;
    let mut connection =
        Connection::open(output(&capture.root, &destination, resume)?)?;
    let engine: String =
        connection.query_row("SELECT version()", [], |row| row.get(0))?;
    if engine.trim_start_matches('v') != "2.0.0" {
        return Err(format!("expected DuckDB 2.0.0, found {engine}").into());
    }
    if !resume {
        staging::initialize(&connection, &capture.binding)?;
    }
    if follow {
        watcher::watch(&capture, &mut connection, resume)?;
    } else if resume {
        println!("staged {} carriers", capture.resume(&mut connection)?);
    } else {
        println!("staged {} carriers", capture.startup(&mut connection)?);
    }
    Ok(())
}
