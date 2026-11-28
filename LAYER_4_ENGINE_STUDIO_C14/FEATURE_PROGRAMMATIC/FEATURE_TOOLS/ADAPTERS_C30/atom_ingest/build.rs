#![forbid(unsafe_code)]

use std::{env, fs, io, path::PathBuf};

fn limit(name: &str, default: usize) -> io::Result<usize> {
    println!("cargo:rerun-if-env-changed={name}");
    match env::var(name) {
        Ok(raw) => raw
            .parse::<usize>()
            .ok()
            .filter(|value| *value > 0)
            .ok_or_else(|| {
                io::Error::new(
                    io::ErrorKind::InvalidInput,
                    format!("{name} must be a positive integer"),
                )
            }),
        Err(env::VarError::NotPresent) => Ok(default),
        Err(error) => Err(io::Error::new(io::ErrorKind::InvalidInput, error)),
    }
}

fn main() -> io::Result<()> {
    let rows = limit("ANECHOIC_INGEST_BATCH_ROWS", 256)?;
    let bytes = limit("ANECHOIC_INGEST_BATCH_BYTES", 64 * 1024 * 1024)?;
    let target = PathBuf::from(env::var_os("OUT_DIR").ok_or_else(|| {
        io::Error::new(io::ErrorKind::NotFound, "Cargo OUT_DIR is missing")
    })?);
    fs::write(
        target.join("batch_limits.rs"),
        format!(
            "pub const BATCH_ROWS: usize = {rows};\n\
             pub const BATCH_BYTES: usize = {bytes};\n"
        ),
    )
}
