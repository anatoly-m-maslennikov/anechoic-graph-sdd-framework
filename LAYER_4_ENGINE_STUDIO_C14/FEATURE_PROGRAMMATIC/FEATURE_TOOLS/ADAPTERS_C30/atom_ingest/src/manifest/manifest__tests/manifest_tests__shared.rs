use super::parse;

#[test]
fn reads_literal_manifest_settings() -> crate::Result<()> {
    let markdown = concat!(
        "---\natom_id: AN-S-1\ntier: -1\ncontainer: {component: C0}\n",
        "context: {template: project_manifest}\nstate: {status: active, version: 1}\n---\n\n",
        "## Example\n\n```python\n",
        "ComponentManifest(name='Wrong', prefix='AQ')\n```\n\n",
        "## Formal Manifest\n\n```python\n",
        "ComponentManifest(prefix='AN', name='Anechoic', ",
        "parameters={'project': {'root': {'prefix': 'dot'}}})\n```\n"
    );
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
    Ok(())
}
