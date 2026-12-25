---
Atom Family: SPEC
Atom ID: AN-S-5727
Concern:
  Subject: Tests Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5727@5
State:
  Status: draft
  Version: 6
---

## Summary

Tests Package Model Declaration

## Meaning

A Tests Package groups tests and supporting files. The `__tests` folder
suffix marks the package and its descendants.

## Test Classification

Classify individual tests by scope, purpose, and design technique. A package
can contain tests with different classifications. A package inventory can
summarize its members.

- **Scope.** Unit tests exercise one unit in isolation. Integration tests
  exercise collaboration across a selected boundary. End-to-end tests
  exercise a complete workflow through its entry point to an observable
  result.
- **Purpose.** Functional tests check specified behavior. Contract tests
  check an interface and its obligations. Performance tests measure specified
  performance properties. Canary tests check selected critical behavior on a
  candidate or deployed target to inform a rollout or health decision.
- **Design technique.** Example-based tests use selected concrete cases.
  Property-based tests (PBT) generate inputs and check a stated property.
  Model-based tests (MBT) derive cases or sequences from a behavioral model
  and compare implementation observations with model expectations.

A test can have several purposes or use several design techniques. For
example, an HTTP contract test can use PBT at integration scope. A browser
workflow test can use MBT at end-to-end scope. A Lean proof establishes a
stated property of the formalized subject. Running model-derived cases
against an implementation provides MBT evidence.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_package_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def tests_package : Node where
  ref := ⟨package.ref.name ++ "//Tests Package"⟩
  properties := []
  authority := "SSOT"

def tests_package_parent : ModelRelationFact :=
  ⟨tests_package.ref.name, is_narrower_than, package.ref.name⟩

namespace TestsPackage

inductive Scope where
  | unit
  | integration
  | endToEnd

inductive Purpose where
  | functional
  | contract
  | performance
  | canary

inductive DesignTechnique where
  | exampleBased
  | propertyBased
  | modelBased

structure TestClassification where
  scope : Option Scope
  purposes : List Purpose
  designTechniques : List DesignTechnique

end TestsPackage

end Anechoic.Model
```
