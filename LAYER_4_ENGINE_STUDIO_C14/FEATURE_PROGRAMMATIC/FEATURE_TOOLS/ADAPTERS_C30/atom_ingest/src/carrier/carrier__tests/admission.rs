use super::parse;

#[test]
fn checks_yaml_characters_and_document_start() {
    for ch in ['\u{1}', '\u{7}', '\u{80}', '\u{fffe}'] {
        let doc = format!("---\n# note{ch}\natom_id: AN-T-1\n---\n");
        assert_eq!(parse(doc.as_bytes()).issue, Some("CARRIER_INVALID"));
    }

    let raw = "---\n# note\u{85}atom_id: AN-T-1\n---\nBody\u{7}";
    let row = parse(raw.as_bytes());
    assert_eq!(row.atom_id.as_deref(), Some("AN-T-1"));
    assert_eq!(row.header, Some("# note\u{85}atom_id: AN-T-1"));
    assert_eq!(row.body, Some("Body\u{7}"));
    let raw = "---\natom_id: \"first\u{85}  second\"\n---\n";
    assert_eq!(
        parse(raw.as_bytes()).atom_id.as_deref(),
        Some("first second")
    );
    let raw = "---\natom_id: \"first\r\u{85}  second\"\n---\n";
    assert_eq!(
        parse(raw.as_bytes()).atom_id.as_deref(),
        Some("first\nsecond")
    );
    for ch in ['\u{2028}', '\u{2029}'] {
        let doc = format!("---\n# note{ch}atom_id: AN-T-1\n---\n");
        assert_eq!(parse(doc.as_bytes()).issue, Some("YAML_UNSUPPORTED"));
    }
    let raw = b"---\n# note\n...\n--- # YAML\natom_id: AN-T-1\n---\n";
    assert_eq!(parse(raw).issue, Some("CARRIER_INVALID"));
    let raw = b"---\n...name: value\n...\n---\n";
    assert_eq!(parse(raw).issue, None);
}

#[test]
fn preserves_unique_anchors_and_rejects_repeated_names() {
    let prefix = "a: &name \"café\"\nb: !!str # &unused\n  ";
    for (tail, issue) in [
        ("&name same", Some("CARRIER_INVALID")),
        ("&unique value", None),
        ("\"&name\"", None),
        ("&café value", Some("CARRIER_INVALID")),
    ] {
        let raw = format!("---\n{prefix}{tail}\n---\n");
        assert_eq!(parse(raw.as_bytes()).issue, issue, "{tail}");
    }
    let raw = b"---\na: &name []\nb: &name {}\n---\n";
    assert_eq!(parse(raw).issue, Some("CARRIER_INVALID"));
}

#[test]
fn accepts_explicit_short_yaml_dates() {
    let raw = b"---\ndate: !!timestamp 2024-1-2\n---\n";
    assert_eq!(parse(raw).issue, None);
    let raw = b"---\ndate: !!timestamp 2024-2-30\n---\n";
    assert_eq!(parse(raw).issue, Some("CARRIER_INVALID"));
}
