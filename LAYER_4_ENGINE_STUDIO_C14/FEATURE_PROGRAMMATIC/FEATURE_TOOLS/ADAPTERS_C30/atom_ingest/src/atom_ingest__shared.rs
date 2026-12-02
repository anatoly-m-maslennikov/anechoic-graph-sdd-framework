#[path = "capture/capture__shared.rs"]
mod capture;
#[path = "carrier/carrier__shared.rs"]
mod carrier;
#[cfg(feature = "event-source")]
#[path = "watcher/source.rs"]
mod event_source;
#[cfg(test)]
mod layout;
#[cfg(feature = "staging")]
#[path = "manifest/manifest__shared.rs"]
mod manifest;
#[cfg(all(test, feature = "staging"))]
#[path = "parser__tests/parser_tests__shared.rs"]
mod parser_tests;
#[cfg(feature = "staging")]
#[path = "staging/staging__shared.rs"]
mod staging;
#[cfg(feature = "staging")]
#[path = "watcher/watcher__shared.rs"]
mod watcher;

use std::{
    env,
    path::{Path, PathBuf},
};

#[cfg(feature = "staging")]
use capture::Capture;
#[cfg(feature = "staging")]
use duckdb::Connection;
#[cfg(feature = "staging")]
use std::{ffi::OsString, fs};

mod limits {
    include!(concat!(env!("OUT_DIR"), "/batch_limits.rs"));
}

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

#[cfg(feature = "staging")]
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
    let mut arguments = env::args_os().skip(1);
    let root = PathBuf::from(arguments.next().ok_or(
        "anechoic-atom-ingest requires a Project root or --studio-capture",
    )?);
    #[cfg(feature = "event-source")]
    if root == Path::new("--event-source") {
        let project = PathBuf::from(
            arguments
                .next()
                .ok_or("event source needs a Project root")?,
        );
        let control = PathBuf::from(
            arguments
                .next()
                .ok_or("event source needs a control path")?,
        );
        let first = arguments.next();
        let fence = first
            .as_ref()
            .is_some_and(|value| value == "--startup-fence");
        let extra =
            if fence { arguments.next() } else { first }.map(PathBuf::from);
        if arguments.next().is_some() {
            return Err("invalid event source option".into());
        }
        return event_source::serve(
            &project,
            &control,
            extra.as_deref(),
            fence,
        );
    }
    if root == Path::new("--studio-capture") {
        let project =
            PathBuf::from(arguments.next().ok_or(
                "usage: anechoic-atom-ingest --studio-capture PROJECT",
            )?);
        if arguments.next().is_some() {
            return Err("Studio capture expects one Project root".into());
        }
        return capture::serve_studio(&project);
    }
    #[cfg(feature = "staging")]
    return standalone(root, arguments);
    #[cfg(not(feature = "staging"))]
    Err("This build only supports --studio-capture PROJECT".into())
}

#[cfg(feature = "staging")]
fn standalone(
    root: PathBuf,
    mut arguments: impl Iterator<Item = OsString>,
) -> Result<()> {
    let usage = concat!(
        "usage: anechoic-atom-ingest ",
        "PROJECT MANIFEST OUTPUT_DIR [--watch] [--skip-archives] [--resume]",
    );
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
