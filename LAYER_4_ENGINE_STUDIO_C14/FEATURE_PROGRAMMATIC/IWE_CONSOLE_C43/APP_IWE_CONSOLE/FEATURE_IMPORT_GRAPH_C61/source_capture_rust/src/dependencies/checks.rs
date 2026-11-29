use super::Parser;

#[test]
fn extracts_dependency_facts_and_rejects_malformed_source()
-> super::super::Result<()> {
    let mut parser = Parser::default();
    for (language, source, dependency, broken) in [
        ("bash", "source './lib.sh'\n", "./lib.sh", "if true; then\n"),
        ("rust", "mod inner;\n", "inner", "mod ;"),
        ("csharp", "using Lib;\n", "Lib", "using ;"),
        (
            "java",
            "import org.example.Lib;",
            "org.example.Lib",
            "import ;",
        ),
        (
            "php",
            "<?php require './lib.php';",
            "./lib.php",
            "<?php function (",
        ),
        ("go", "package main\nimport \"fmt\"\n", "fmt", "package\n"),
        (
            "hcl",
            "module \"db\" { source = \"./lib\" }",
            "./lib",
            "module {",
        ),
        ("cpp", "#include \"lib.hpp\"\n", "lib.hpp", "int main( {"),
    ] {
        let (status, facts) = parser
            .extract(language, source)?
            .ok_or("missing dependency grammar")?;
        assert_eq!(status, "parsed", "{language}");
        assert!(facts.imports.iter().any(|row| row.0 == dependency));
        let (status, facts) = parser
            .extract(language, broken)?
            .ok_or("missing dependency grammar")?;
        assert_eq!(status, "parse_error", "{language}");
        assert!(facts.imports.is_empty());
    }
    Ok(())
}
