use std::path::Path;

use super::Project;

mod variants;

const FILE: &str = "AN-S-1-SPEC-PROJECT_MANIFEST--test.md";

const MARKDOWN: &str = concat!(
    "---\natom_family: SPEC\natom_id: AN-S-1\n",
    "tier: -1\ncontainer: {component: C0}\n",
    "context: {template: project_manifest}\n",
    "state: {status: active, version: 1, ",
    "updated_at: '2026-11-28T00:00:00Z'}\n---\n\n",
    "## Example\n\n```python\n",
    "ComponentManifest(name='Wrong', prefix='AQ')\n```\n\n",
    "## Formal Manifest\n\n```python\n",
    "from anechoic.model import ComponentManifest\n",
    "ComponentManifest(prefix='AN', name='Anechoic', ",
    "parameters={'project': {'root': {'prefix': 'dot'}}})\n```\n"
);

fn parse(raw: &[u8]) -> crate::Result<Project> {
    super::parse(raw, Path::new(FILE))
}

#[test]
fn fuzzes_manifest_parsing_against_declared_prefix() {
    for seed in [MARKDOWN.to_owned(), MARKDOWN.replace('\n', "\r\n")] {
        crate::parser_tests::mutate(seed.as_bytes(), |input| {
            if let Ok(project) = parse(input) {
                assert_eq!(project.prefix, "AN");
            }
        });
    }
}

#[test]
fn reads_literal_manifest_settings() -> crate::Result<()> {
    let markdown = MARKDOWN;
    let project = parse(markdown.as_bytes())?;
    assert_eq!(project.prefix, "AN");
    assert_eq!(project.name, "anechoic");
    assert_eq!(project.marker, Some('.'));
    let dynamic = markdown.replace("prefix='AN'", "prefix=get_prefix()");
    assert!(parse(dynamic.as_bytes()).is_err());
    let dynamic =
        markdown.replace("'dot'}}}", "'dot'}}, 'ignored': read_settings()}");
    assert!(parse(dynamic.as_bytes()).is_err());
    assert!(
        parse(
            markdown
                .replace("status: active", "status: draft")
                .as_bytes()
        )
        .is_err()
    );
    let unicode = markdown.replace("name='Anechoic'", "name='Straße'");
    assert_eq!(parse(unicode.as_bytes())?.name, "strasse");
    let wrong = markdown.replace("prefix='AN'", "prefix='AQ'");
    assert!(parse(wrong.as_bytes()).is_err());
    let extra = markdown
        .replace("ComponentManifest(prefix", "pass\nComponentManifest(prefix");
    assert!(parse(extra.as_bytes()).is_err());
    let typed = markdown.replace(
        "tier: -1\ncontainer: {component: C0}",
        "structure: {tier: -1, container: {component: C0}}",
    );
    assert_eq!(parse(typed.as_bytes())?.name, "anechoic");
    for (before, after) in [
        ("atom_family: SPEC", "atom_family: TKT"),
        (", updated_at: '2026-11-28T00:00:00Z'", ""),
        (
            "from anechoic.model import ComponentManifest",
            "from other.model import ComponentManifest",
        ),
        ("from anechoic.model import ComponentManifest\n", ""),
        ("## Formal Manifest", "## **Formal Manifest**"),
    ] {
        assert!(parse(markdown.replace(before, after).as_bytes()).is_err());
    }
    let ambiguous = format!(
        "{markdown}\n## Claim\n\n### Formal Claim\n\n```python\nignored()\n```\n"
    );
    assert!(parse(ambiguous.as_bytes()).is_err());
    for valid in [
        "2026-11-28T17:52Z",
        "2026-11-28T17:52+00:00",
        "20261128T1752Z",
        "2026-W48-6T17:52",
        "2026-11-28T24:00",
        "2026-11-28T24:00:00.0000001+01:00",
    ] {
        assert!(
            parse(markdown.replace("2026-11-28T00:00:00Z", valid).as_bytes())
                .is_ok(),
            "{valid}"
        );
    }
    for invalid in [
        "2026-11-28  17:52:19",
        "2026-11- 8",
        "2026-11-28T12:13.5",
        "2026-11-28T12:13+01:02.1",
        "2026-11-28T24:00:00.000001",
        "9999-12-31T24:00",
    ] {
        let raw = markdown.replace("2026-11-28T00:00:00Z", invalid);
        assert!(parse(raw.as_bytes()).is_err(), "{invalid}");
    }
    let huge =
        markdown.replace("version: 1,", "version: 9223372036854775808,");
    assert!(parse(huge.as_bytes()).is_ok());
    let grouped = markdown.replace(
        "atom_family: SPEC\natom_id: AN-S-1\ntier: -1\ncontainer: {component: C0}\ncontext: {template: project_manifest}",
        "identity: {atom_id: AN-S-1}\ncontext: {template: project_manifest, tier: -1, container: {component: C0}}",
    );
    assert!(parse(grouped.as_bytes()).is_ok());
    assert!(
        parse(
            grouped
                .replace("{atom_id: AN-S-1}", "{id: AN-S-1}")
                .as_bytes()
        )
        .is_err()
    );
    assert!(
        super::parse(
            grouped.as_bytes(),
            Path::new("AN-S-9-SPEC-PROJECT_MANIFEST--wrong.md")
        )
        .is_err()
    );

    let layout = "'folder_layout': {'active_spec_by_tier': {'0': '.', '1': '01_ARCHITECTURE', '2+': '_{viewpoint}/{subviewpoints}'}}";
    let configured =
        markdown.replace("parameters={", &format!("parameters={{{layout},"));
    assert!(parse(configured.as_bytes()).is_ok());
    assert!(
        parse(configured.replace("01_ARCHITECTURE", "01_DRAFT").as_bytes())
            .is_err()
    );
    let duplicate =
        configured.replace("'project': {", &format!("'project': {{{layout},"));
    assert!(parse(duplicate.as_bytes()).is_err());
    let runtime = markdown.replace("parameters={", "parameters={'runtime': {'journal.storage': 'duckdb', 'journal': {'storage': 'disk'}},");
    assert!(parse(runtime.as_bytes()).is_err());
    Ok(())
}
