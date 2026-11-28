use super::parse;

#[test]
fn extracts_native_fields_and_preserves_body() {
    let row = parse(
        b"---\r\natom_id: AN-T-1\r\n\
          state: {status: active, version: 1}\r\n---\r\nBody\r\n",
    );
    assert_eq!(row.atom_id.as_deref(), Some("AN-T-1"));
    assert_eq!(row.status.as_deref(), Some("active"));
    assert_eq!(row.version, Some(1));
    assert_eq!(row.body, Some("Body\r\n"));
    assert_eq!(row.issue, None);
}

#[test]
fn catches_duplicate_keys_and_aliases() {
    let duplicate = parse(b"---\na: {x: 1, x: 2}\n---\nBody");
    assert_eq!(duplicate.issue, Some("YAML_DUPLICATE_KEY"));
    let alias = parse(b"---\na: &x 1\nb: *x\n---\nBody");
    assert_eq!(alias.issue, Some("YAML_UNSUPPORTED"));
    let undefined = parse(b"---\na: *x\n---\nBody");
    assert_eq!(undefined.issue, Some("YAML_UNSUPPORTED"));
}

#[test]
fn matches_python_key_and_tag_checks() {
    for key in ["1", "ON", "0x10", "1.2", "null", "2026-11-28"] {
        let raw = format!("---\na: {{{key}: bad}}\n---\n");
        assert_eq!(parse(raw.as_bytes()).issue, Some("YAML_INVALID"));
    }
    assert_eq!(parse(b"---\n'1': good\n---\n").issue, None);
    assert_eq!(parse(b"---\n!!str 1: good\n---\n").issue, None);
    for raw in [
        b"---\natom_id: !unknown X\n---\n".as_slice(),
        b"---\na: !unknown {b: c}\n---\n",
        b"---\na: !unknown [b]\n---\n",
    ] {
        assert_eq!(parse(raw).issue, Some("CARRIER_INVALID"));
    }
}

#[test]
fn resolves_yaml_values_and_identity_aliases() {
    for (spelling, expected) in [
        ("010", Some(8)),
        ("0x10", Some(16)),
        ("1_000", Some(1000)),
        ("1:10", Some(70)),
        ("'7'", None),
        ("!!str 7", None),
    ] {
        let raw = format!(
            "---\nidentity: {{id: AN-T-1}}\nstate: {{version: {spelling}}}\n---\n"
        );
        let row = parse(raw.as_bytes());
        assert_eq!(row.issue, None, "{spelling}");
        assert_eq!(row.atom_id.as_deref(), Some("AN-T-1"));
        assert_eq!(row.version, expected, "{spelling}");
    }
    let conflict =
        parse(b"---\natom_id: AN-T-1\nidentity: {id: AN-T-2}\n---\n");
    assert_eq!(conflict.issue, Some("CARRIER_ALIAS_CONFLICT"));
    for text in [
        "a: !!int nope",
        "a: !!omap [bad]",
        "a: !!pairs [{a: 1, b: 2}]",
        "a: 2026-02-31",
        "a: !!binary A",
    ] {
        let raw = format!("---\n{text}\n---\n");
        assert_eq!(
            parse(raw.as_bytes()).issue,
            Some("CARRIER_INVALID"),
            "{text}"
        );
    }
    assert_eq!(
        parse(b"---\n!!set {a: null}\n---\n").issue,
        Some("YAML_INVALID")
    );
    assert_eq!(
        parse(b"---\natom_id: ! AN-T-1\na: !!omap [{1: a}]\n---\n").issue,
        None
    );
}
