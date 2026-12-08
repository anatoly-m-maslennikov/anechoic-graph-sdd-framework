---
atom_family: SPEC
atom_id: AN-S-2606
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 6
  updated_at: 2026-11-05 22:47:24 +0400
---

## Summary

Declare Node

## Claim

### Prose Claim

In the selected effective MODEL, each logical model entity selected by Node or Node.** has exactly one outgoing IS_DECLARED_BY Relation to its qualified canonical declaring Requirement/Form Declaration Atom. This named outgoing permission applies to model entities, including Node Properties, and does not impose an ownership requirement on runtime instances. Derive the view only from a GOVERNS fact satisfying the declaring ownership qualification; do not store a second fact or infer any other inverse permission. The target-omitted bound counts each selected model entity’s outgoing links within the Relation Declaration’s qualified endpoint domain.

### Formal Claim

```CFEL
# model
(Node, Node.**) {::0}((*));

Node {::0}((IS_PROPERTY_OF));

(Node, Node.**) {::0..1}((IS_PROPERTY_OF));

(Node, Node.**) {::1}((IS_DECLARED_BY));

Node {::0+}((NARROWER_THAN)) Node;

Node {::0+}((HAS_NARROWER)) Node;

Node.** {::1}((IS_PROPERTY_OF)) (Node, Node.**);

Atom.Header.** {::0..1}((IS_ORDERED_RIGHT_AFTER)) Atom.Header.**;

Atom.Header.** {::0..1}((IS_ORDERED_RIGHT_BEFORE)) Atom.Header.**;

Atom.Content.** {::0..1}((IS_ORDERED_RIGHT_AFTER)) Atom.Content.**;

Atom.Content.** {::0..1}((IS_ORDERED_RIGHT_BEFORE)) Atom.Content.**;

(Node, Node.**) {::0+}((HAS_PROPERTY)) Node.**;

Node.** {::0+}((HAS_INSTANCE)) Node.**//;

IF $model_node in (Node, Node.**) THEN (
IF ($model_node {=0}((IS_PROPERTY_OF)))
THEN ($model_node >| (Independence == Primary Node));
);

IF $model_node_2 in (Node, Node.**) THEN (
IF ($model_node_2 {=1}((IS_PROPERTY_OF)))
THEN ($model_node_2 >| (Independence == Property))
AND ($model_node_2 {==0}((HAS_NARROWER)));
);

# instances
Node//$node;

($node, $node.**) {::0}((*));

$node {::0+}((INSTANCE_OF)) Node;

Node {::0+}((HAS_INSTANCE)) $node;

$node.** {::1}((IS_PROPERTY_OF)) ($node, $node.**);

$node.** {::1}((INSTANCE_OF)) Node.**;

Node.**//{::0..1};

($node, $node.**) {::0+}((HAS_PROPERTY)) $node.**;
```

## Semantics

A Node can be the Host or Target of a Relation.
