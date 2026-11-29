use super::parse;

mod admission;
#[path = "framing.rs"]
mod framing;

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

#[test]
fn compares_resolved_header_aliases() {
    let tag = parse(b"---\natom_id: !<tag:yaml.org,2002:str> AN-T-1\na: !<tag:yaml.org,2002:int> 7\n---\n");
    assert_eq!(tag.issue, None);
    assert_eq!(tag.atom_id.as_deref(), Some("AN-T-1"));
    for header in [
        "atom_id: no\nidentity: {id: yes}",
        "atom_id: null\nidentity: {id: false}",
        "atom_id: AN-T-1\nidentity: invalid",
        "context: {role: Plan}\ncontent_role: Spec",
        "state: {updated_at: yesterday}\nupdated_at: today",
        "context: {container: {component: C1}}\ncontainer: {component: C2}",
        "topics: {main_subject: [First]}\nsubjects: {governs: [Second]}",
    ] {
        let raw = format!("---\n{header}\n---\n");
        assert_eq!(
            parse(raw.as_bytes()).issue,
            Some("CARRIER_ALIAS_CONFLICT"),
            "{header}"
        );
    }
    for header in [
        "atom_id: no\nidentity: {id: false}",
        "state: {updated_at: 2026-11-28T00:00:00Z}\nupdated_at: 2026-11-28T04:00:00+04:00",
        "context: {role: Plan}\ncontent_role: Plan",
        "topics: {main_subject: [First]}\nsubjects: {governs: [First]}",
    ] {
        assert_eq!(
            parse(format!("---\n{header}\n---\n").as_bytes()).issue,
            None,
            "{header}"
        );
    }
}

#[test]
fn respects_scalar_and_document_limits() {
    let number = parse("---\nstate: {version: !!int １２}\n---\n".as_bytes());
    assert_eq!(number.version, Some(12));
    let huge = format!("---\nnumber: {}\n---\n", "1".repeat(4_301));
    assert_eq!(parse(huge.as_bytes()).issue, Some("CARRIER_INVALID"));
    for tag in ["pairs", "omap"] {
        let raw =
            format!("---\nstate: {{version: !!{tag} []}}\nversion: []\n---\n");
        assert_eq!(parse(raw.as_bytes()).issue, None);
    }
    let second = b"---\na: b\n...\n--- # second YAML document\nc: d\n---\n";
    assert_eq!(parse(second).issue, Some("CARRIER_INVALID"));
}
