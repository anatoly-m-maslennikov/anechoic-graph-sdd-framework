use std::path::Path;

use super::{MARKDOWN, parse};

#[test]
fn admits_both_static_manifest_forms() -> crate::Result<()> {
    let wrapped = MARKDOWN
        .replace("## Formal Manifest", "## Claim\n\n### Formal Claim")
        .replace(
            "from anechoic.model import ComponentManifest\n",
            "from anechoic.formal_claims import declare_entity\n\
             from anechoic.model import ProjectManifest\n",
        )
        .replace(
            "ComponentManifest(prefix='AN'",
            concat!(
                "declare_entity(entity_name='Project Manifest', ",
                "instance=ProjectManifest(prefix='AN'"
            ),
        )
        .replace("}}})\n", "}}}))\n");
    assert_eq!(parse(wrapped.as_bytes())?.prefix, "AN");
    let wrong = wrapped
        .replace("entity_name='Project Manifest'", "entity_name='Other'");
    assert!(parse(wrong.as_bytes()).is_err());
    let path = Path::new("README.md");
    assert!(super::super::parse(MARKDOWN.as_bytes(), path).is_err());
    Ok(())
}

#[test]
fn matches_native_markdown_and_optional_parameters() -> crate::Result<()> {
    let (header, body) = MARKDOWN
        .split_once("\n---\n")
        .ok_or("missing fixture delimiter")?;
    let body = body.replace('\n', "\r");
    let raw = format!("{header}\n---\n{body}");
    assert_eq!(parse(raw.as_bytes())?.prefix, "AN");

    let folded = MARKDOWN
        .replace("Formal Manifest", "Formal Manifeſt")
        .replace(
            "```python\nfrom anechoic.model",
            "```python anechoic-edſl\nfrom anechoic.model",
        );
    assert_eq!(parse(folded.as_bytes())?.prefix, "AN");

    let parsed = |parameters: &str| {
        let raw = MARKDOWN
            .replace("{'project': {'root': {'prefix': 'dot'}}}", parameters);
        parse(raw.as_bytes())
    };
    for parameters in [
        "{'project': 'custom'}",
        "{'root': 'legacy'}",
        "{'paths': ['artifacts']}",
        "{'project': {'root': 'legacy'}, 'quota': --2}",
    ] {
        assert_eq!(parsed(parameters)?.marker, None);
    }
    assert!(
        parsed("{'project': 'custom', 'root': {'prefix': 'dot'}}").is_err()
    );
    assert!(parsed("{'quota': --True}").is_err());
    Ok(())
}
