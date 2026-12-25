use std::{
    env, fs,
    path::{Path, PathBuf},
    process::Command,
};

const SOURCE_COMMIT: &str = "d54cbbe3df17e8e5ce68312f483b4155836112aa";

fn run(command: &mut Command) {
    let status = command
        .status()
        .unwrap_or_else(|error| panic!("{command:?}: {error}"));
    assert!(status.success(), "{command:?} failed: {status}");
}

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    if env::var_os("CARGO_FEATURE_C202_NATIVE_OPEN").is_none() {
        return;
    }
    for var in ["C202_DUCKDB_SOURCE_PACKAGE", "DUCKDB_LIB_DIR", "CXX", "AR"] {
        println!("cargo:rerun-if-env-changed={var}");
    }
    let target = env::var("TARGET").expect("Cargo target");
    assert_eq!(
        target,
        env::var("HOST").expect("Cargo host"),
        "C202 native opener requires a native build"
    );
    let target_os = env::var("CARGO_CFG_TARGET_OS").expect("Cargo target OS");
    let cxx_runtime = match target_os.as_str() {
        "macos" => "c++",
        "linux" => "stdc++",
        _ => panic!("C202 native opener requires macOS or Linux"),
    };
    let downloaded =
        cfg!(feature = "duckdb-download") && env::var_os("DEP_DUCKDB_INCLUDE").is_some();
    assert!(
        env::var_os("DUCKDB_LIB_DIR").is_some() || downloaded,
        "set DUCKDB_LIB_DIR to the pinned native DuckDB library, or enable duckdb-download"
    );
    let package = PathBuf::from(
        env::var_os("C202_DUCKDB_SOURCE_PACKAGE")
            .expect("set C202_DUCKDB_SOURCE_PACKAGE to the locked libduckdb-sys source package"),
    );
    let release = package.join(".duckdb-release");
    let archive = package.join("duckdb.tar.gz");
    for path in [&release, &archive] {
        println!("cargo:rerun-if-changed={}", path.display());
    }
    let metadata = fs::read_to_string(release).expect("read DuckDB release metadata");
    assert!(
        metadata
            .lines()
            .any(|line| line == "DUCKDB_RELEASE_VERSION=v2.0.0")
            && metadata
                .lines()
                .any(|line| line.strip_prefix("DUCKDB_RELEASE_COMMIT=") == Some(SOURCE_COMMIT)),
        "C202 native opener requires the exact DuckDB v2.0.0 source pin"
    );

    let out = PathBuf::from(env::var_os("OUT_DIR").expect("Cargo output directory"));
    let proto = Path::new("native/c202_existing_open");
    let source = proto.join("c202_existing_open.cpp");
    for path in [&source, &proto.join("c202_existing_open.hpp")] {
        println!("cargo:rerun-if-changed={}", path.display());
    }
    run(Command::new("tar")
        .arg("-xzf")
        .arg(archive)
        .arg("-C")
        .arg(&out)
        .arg("duckdb/src/include"));
    let object = out.join("c202_existing_open.o");
    let lib = out.join("libanechoic_c202_open.a");
    run(
        Command::new(env::var_os("CXX").unwrap_or_else(|| "c++".into()))
            .args(["-std=c++17", "-DNDEBUG", "-fPIC", "-I"])
            .arg(out.join("duckdb/src/include"))
            .arg("-c")
            .arg(source)
            .arg("-o")
            .arg(&object),
    );
    run(
        Command::new(env::var_os("AR").unwrap_or_else(|| "ar".into()))
            .arg("crs")
            .arg(lib)
            .arg(object),
    );
    println!("cargo:rustc-link-search=native={}", out.display());
    println!("cargo:rustc-link-lib=static=anechoic_c202_open");
    println!("cargo:rustc-link-lib=dylib={cxx_runtime}");
}
