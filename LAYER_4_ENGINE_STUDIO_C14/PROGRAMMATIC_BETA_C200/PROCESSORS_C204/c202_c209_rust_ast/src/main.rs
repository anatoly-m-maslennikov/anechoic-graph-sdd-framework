use std::{env, fs, process};

use syn::{spanned::Spanned, Item};

fn fail(message: impl AsRef<str>) -> ! {
    eprintln!("c202-c209-rust-ast: {}", message.as_ref());
    process::exit(1);
}

fn main() {
    let arguments: Vec<String> = env::args().collect();
    if arguments.len() != 3 {
        fail("usage: c202-c209-rust-ast SOURCE_PATH EXPECTED_TOP_LEVEL_FUNCTION");
    }
    let source = fs::read_to_string(&arguments[1])
        .unwrap_or_else(|error| fail(format!("cannot read {}: {error}", arguments[1])));
    let parsed = syn::parse_file(&source)
        .unwrap_or_else(|error| fail(format!("invalid Rust syntax in {}: {error}", arguments[1])));
    let matches: Vec<_> = parsed.items.iter().filter_map(|item| match item {
        Item::Fn(function) if function.sig.ident == arguments[2] => Some(function),
        _ => None,
    }).collect();
    if matches.len() != 1 {
        fail(format!("{}: expected exactly one top-level function named {}, found {}",
                     arguments[1], arguments[2], matches.len()));
    }
    let start = matches[0].span().start();
    let end = matches[0].span().end();
    if start.line == 0 || end.line < start.line {
        fail("syn did not provide valid source coordinates");
    }
    println!("{}\t{}", start.line, end.line);
}
