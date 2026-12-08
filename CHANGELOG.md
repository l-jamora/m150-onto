# Changelog

All notable changes to M150-Onto are documented here. This project follows [Semantic Versioning](https://semver.org).

---

## [Unreleased]

## [0.10.1] — 2026-12-08

Patch release: contributor metadata. No change to classes, properties or individuals.

### Changed
- `dcterms:contributor` gives the full name, Raquel Valles Gómez (ORCID unchanged); the OntoParser banner uses the same name.
- WIDOCO documentation in `docs/` rebuilt for 0.10.1.

## [0.10.0] — 2026-12-05

Minor release: alignments with FOAF and GeoSPARQL 1.1. No existing class, property or individual changed its IRI; parsed data stays valid.

### Added
- Alignments with established vocabularies (declared, not imported, so no external axioms enter the ontology or its importers): `Agent`, `Person` and `Organization` are subclasses of `foaf:Agent`, `foaf:Person` and `foaf:Organization`; `Component` is a subclass of `geo:Feature`, `GeometryObject` of `geo:Geometry` and `hasGeometryObject` a sub-property of `geo:hasGeometry` (GeoSPARQL 1.1). The coordinates stay as geometry points (GP), not as `geo:asWKT` literals. Motivation: FOOPS! check VOC2 (reuse of external vocabularies), which annotation properties such as `dcterms:` do not satisfy.

## [0.9.1] — 2026-12-03

Patch release: removes leftover example individuals. No change to classes, properties or reference-table individuals.

### Removed
- The five example individuals `Manhole001`, `Manhole002`, `Manhole003`, `PipeSection001` and `PipeSection002` (Protégé test data from May 2026, linked via `flowsTo`; used nowhere in the repository). The other individuals (`M150_RT*` reference-table entries, `Role`, `Orientation` and `FlowingDirection` values) stay.

## [0.9.0] — 2026-12-03

Persistent IRI: the ontology moves from GitHub Pages to a w3id.org IRI. The motivation is the FAIR check with FOOPS!, which flagged the missing persistent IRI (PURL1), a version IRI that did not resolve (VER2), the assessed URL differing from the ontology IRI (URI2) and the ontology not being listed in LOV. The documentation and serializations stay on GitHub Pages; https://w3id.org/m150-onto redirects to them (content negotiation), and https://w3id.org/m150-onto/<version> redirects to the files of the release tag.

**Breaking: ontology IRI and namespace moved to https://w3id.org/m150-onto.** Every class, property and individual IRI changed from `https://l-jamora.github.io/m150-onto#X` to `https://w3id.org/m150-onto#X`. Downstream users must:
- change the prefix/namespace in queries, SHACL shapes and code to `https://w3id.org/m150-onto#`;
- change `owl:imports` to `https://w3id.org/m150-onto` (and the entry in `catalog-v001.xml`, which maps the new IRI to the local `m150-onto.rdf`);
- regenerate parsed data with the OntoParser, since existing `m150-onto-parsed.rdf` files use the old namespace.

The ontology has no other changes: the axioms are the same as in 0.8.0 apart from the IRIs.

### Changed
- `owl:Ontology` IRI, `xml:base`, default namespace and `vann:preferredNamespaceUri` are `https://w3id.org/m150-onto(#)`; `owl:versionIRI` is `https://w3id.org/m150-onto/0.9.0`; `owl:priorVersion` points to the old `https://l-jamora.github.io/m150-onto/0.8.0` for continuity.
- OntoParser output imports `https://w3id.org/m150-onto`; the parsed ontology is named `https://w3id.org/m150-onto/parsed`.
- Scripts, tests, chatbot and README use the new namespace.
- WIDOCO documentation in `docs/` rebuilt for 0.9.0 (with a newer WIDOCO release than 0.8.0).

### Fixed

- The logo on the WIDOCO page (`docs/index.html`) is shown at a readable size (160 px high instead of WIDOCO's malformed `width="50/"`).

## [0.8.0] — 2026-12-02

Ontology tightening: separate record links from grouping properties, domains and ranges on all properties, disjointness, unique names and characteristics. Several changes alter inferences, so treat this as a breaking change for anyone who queries or reasons over M150-Onto data.

### Ontology (`m150-onto.rdf`)

#### Added
- Classes `NodeStructure` (KA), `Measurement` (HM), `FormatData` (FD) for records that were plain `owl:Thing` individuals, and `Agent` as superclass of `Person` and `Organization`.
- Record-link properties `hasGeometryObject` (Component to GeometryObject, sub-property of `renderedBy`), `hasGeometryPoint`, `hasMeasurement` and `hasNodeStructure`. They are not under any `*Data` grouping property.
- `isTopNodeOf` / `isBottomNodeOf` (Node to PipeSection) as the real inverses of `hasPipeSectionTopNodeDesignation` / `hasPipeSectionBottomNodeDesignation`.
- `hasPipeSectionParentDesignation` (`xsd:string`) for HG012 (Kind von), which was mapped to `isChildOf`.
- Domains on all grouping properties (`hasBasicData` Component, `hasPipeSectionBasicData` PipeSection, `hasNodeBasicData` Node, `hasInspectionData` InspectionReport, `hasConditionData` ConditionReport, `hasGeometryObjectData` GeometryObject, `hasGeometryPointData` GeometryPoint, `hasMeasurementData` Measurement, `hasNodeStructureData` NodeStructure, and the matching `…DataProperty` groups), on `renderedBy`, `renders`, `inspectedIn`, `hasRole`, `isChildOf` and `isParentOf`.
- `AllDisjointClasses` for all top-level classes and for the sibling classes of `Reference`, `InformationEntity`, `SpatialEntity`, `Photo`, `Directionality`, `Report` and `Agent`, and for `GeometryObject` / `GeometryPoint`.
- `owl:AllDifferent` for the named individuals of each `Reference` subclass, of `Role` and of `Directionality`.

#### Changed
- `ConditionReport` is a subclass of `Report`, no longer of `InspectionReport`. `isChildOf` (domain ConditionReport, range InspectionReport, functional) and `isParentOf` carry the link.
- `GeometryPoint` is a subclass of `Geometry`, no longer of `GeometryObject`.
- `hasPipeSectionTopNodeDesignation` / `hasPipeSectionBottomNodeDesignation`: range Node, functional, sub-properties of `flowsFrom` / `flowsTo`; the wrong `owl:inverseOf` between them and the `owl:equivalentProperty` links to `flowsFrom` / `flowsTo` are removed. `flowsFrom` / `flowsTo` now have domain and range Component.
- `hasConditionData`, `hasMeasurementData` and their `…DataProperty` twins are no longer under `hasInspectionData(Property)`. `hasReport`, `hasReportDate` and `hasReporter`, which both inspection and condition records use, now have domain `Report` and are no longer under `hasInspectionData(Property)`.
- `hasClient` has range `Agent`; `hasRole` has domain `Agent` and `isRoleOf` range `Agent`.
- `hasVideoStorageMediumName` (HI115/KI115, free text) is now a datatype property (`xsd:string`) instead of an object property to `VideoStorageMedium`.
- `hasPipeSectionEndPointDesignation` (HG005, free designation A33) is now a functional datatype property (`xsd:string`) instead of an object property without a range.
- All leaf datatype properties are functional. `hasPipeSectionInspectionDirection`, `hasPipeSectionConnectingPipeStationingDirection` and `inspects` are functional too.

### OntoParser

#### Changed
- Records are linked with the new link properties; `NodeStructure`, `Measurement` and `FormatData` individuals are created for KA, HM and FD.
- Reference placeholders are typed with the `rdfs:range` class of the property, not only with `Reference`.
- Datatype values are set per functional property; `hasVideoStorageMediumName`, `hasPipeSectionParentDesignation` follow the new mapping, and values are coerced by their declared range. Free-text string fields are no longer turned into dates.
- `_apply_mapping()` now uses `issubclass(prop, owl.DatatypeProperty)`; the former `isinstance` check was always false, so the CSV column decided.

#### Added
- `tests/test_domains.py`: every property mapped in the CSV has a domain that fits its record class, and the link properties are not under a `*Data` group.

---

## [0.7.0] — 2026-12-02

Parser-only release: no class, property or axiom changes. The OntoParser no longer merges or drops XML records, and no longer mints invalid IRIs. Existing IRIs that were already unique are unchanged; records whose key fields coincide now get their own `_2`, `_3`, ... individuals.

### OntoParser

#### Fixed
- XML records whose key fields coincide are no longer merged into one individual (issue #45). Examples: two findings with the same code at the same station, the same finding in two inspections of one pipe, two inspections without a date, two pipe sections with the same `HG001`. The first record keeps its IRI; later ones get `_2`, `_3`, ... and a warning. IRIs that were already unique are unchanged.
- `HZ`/`KZ` records without station or code are kept (`NoStation`/`NoCode`) instead of being skipped silently.
- `GO`/`GP` geometry records of nodes (`KG`) are parsed; before, only pipe geometry was.
- Placeholder reference IRIs built from free text are sanitized (issue #46); `_create_individual()` now refuses any name that is not a valid IRI local name.

#### Added
- Record-count check: after parsing, the parser warns when the number of XML records of a type differs from the individuals created for it.
- `tests/test_record_uniqueness.py` with a synthetic fixture covering the collision and IRI cases.

---

## [0.6.1] — 2026-12-01

Metadata-only release: no class, property or axiom changes. Adds the Zenodo DOI and the logo and fixes the findings of the FOOPS! check on 0.6.0 (missing DOI and logo, labels).

### Ontology (`m150-onto.rdf`)

#### Added
- `bibo:doi` (concept DOI 10.5281/zenodo.24711762) and `foaf:logo` (`https://l-jamora.github.io/m150-onto/logo.png`) on the `owl:Ontology`.
- English `rdfs:label` on the 222 terms that had none (117 object properties, 90 datatype properties, 15 named individuals), generated by `Scripts/7_generate_labels.py` from the local names only. Existing labels are unchanged.
- `owl:versionInfo` 0.6.1, `owl:versionIRI` `.../0.6.1`, `owl:priorVersion` `.../0.6.0`.

#### Changed
- `dcterms:bibliographicCitation` now cites the Zenodo record: Jamora, L. (2026). M150-Onto. Zenodo. https://doi.org/10.5281/zenodo.24711762.

### Repository

#### Added
- `docs/logo.svg` and `docs/logo.png`; DOI badge and Zenodo citation in the README; `identifiers` block and `doi` in `CITATION.cff`.
- Tests that `bibo:doi` and `foaf:logo` are present and that every class and property has an English label.

### Documentation
- WIDOCO documentation regenerated for 0.6.1 (DOI, logo, citation).

---

## [0.6.0] — 2026-12-01

Metadata-only release: no class, property or axiom changes. Prepares the repository for archiving on Zenodo (#44).

### Ontology (`m150-onto.rdf`)

#### Added
- FAIR header metadata on the `owl:Ontology`: `dcterms:publisher`, `created`, `issued`, `modified`, `source`, `bibliographicCitation` and `bibo:status`; creator (Luis Jamora) and contributor (Raquel Valles) now carry names next to their ORCIDs. `bibo:doi` follows once the Zenodo DOI exists.
- English `rdfs:comment` on all 256 classes and properties that had no description (58 classes, 108 object properties, 90 datatype properties), generated by `Scripts/6_generate_definitions.py` from the ontology's own labels and axioms and the field codes in the parser mapping. No text of DWA-M 150 is reproduced.
- `owl:versionInfo` 0.6.0, `owl:versionIRI` `.../0.6.0`, `owl:priorVersion` `.../0.5.0`.

#### Changed
- `dcterms:description` rewritten as a short current description (it mentioned the bachelor thesis and misspelled "assessment"); the thesis abstract stays in `dcterms:abstract`.
- `vann:preferredNamespacePrefix` changed from `m150-onto` to `m150onto`, the form prefix.cc accepts (no dash). Namespace IRIs are unchanged.

### Repository

#### Added
- `CITATION.cff` and `tests/test_fair_metadata.py` (header fields, version in sync with `CITATION.cff`, every term described).

#### Removed
- `M150-Onto_Metamodel_Rework.xlsx` is no longer tracked or distributed (it stays a local working file): it reproduces the DWA-M 150 field tables, which are copyrighted.

### Documentation
- WIDOCO documentation in `docs/` rebuilt for 0.6.0.

---

## [0.5.0] — 2026-11-16

### Breaking changes

- OntoParser individuals are prefixed `PARSED_` instead of `Beispiel_` (e2b05be). All IRIs of parsed individuals change; downstream data and queries (e.g. SDCO's parsed file) must be regenerated or updated.

### Ontology (`m150-onto.rdf`)

#### Added
- `rdfs:label` in German and English on all 82 classes. German labels follow the DWA-M 150 reference table titles and the field names of the metamodel spreadsheet; where the two differ (RT124, RT213), the DWA-M 150 text is used (7ddd47d).
- `rdfs:comment` definitions on 24 major classes and `rdfs:isDefinedBy` (DWA-M 150, or the reference table) on classes that represent DWA-M 150 concepts (7ddd47d).
- `vann:usageNote` annotation property; `owl:versionInfo` bumped to 0.5.0, `owl:priorVersion` 0.4.0.

#### Changed
- The naming guidance of `Geometry`, `Reference` and `Report` moved from `rdfs:comment` to `vann:usageNote`. The `Reference` guidance now describes table entries as individuals, and the node template of `Report` reads `Condition[KG001]_…` instead of `Condition[HG001]_…` (7ddd47d).

### OntoParser (`ontoparser/`)

#### Fixed
- Three kinds of parser-created individuals had no prefix (5 individuals in the DWA example file): Reference placeholders (`M150_RT…_PLACEHOLDER`), free-text fallback individuals (e.g. `CoordinateSystem_GK`) and RT rows for codes missing from the ontology. They are now prefixed (e2b05be).
- GP002 values (`hasCoordinateSystem`) become `CoordinateSystem` individuals instead of untyped `owl:Thing` (e2b05be).

### Chatbot (`chatbot/`)

#### Changed
- Prompts and README updated to the `PARSED_` prefix (e2b05be).

---

## [0.4.0] — 2026-11-16

### Breaking changes

- Namespace switched from slash-based to hash-based IRIs: the ontology now lives at `https://l-jamora.github.io/m150-onto#` (11f8f57, closes #34). All IRIs of classes, properties and named individuals change.
- Classes `Inspection` renamed to `InspectionReport` and `Condition` renamed to `ConditionReport` (e219a06).
- `hasAssessmentDate`, `hasClassificationDate` and `hasReportDate` now have range `xsd:dateTime` instead of `xsd:date`, because owlready2 does not support `xsd:date` (5cf2c60, closes #39).
- OntoParser output now `owl:imports` the base ontology instead of duplicating its TBox (316b88f, closes #36).
- Individual IRIs of pipe (HI) inspections change because of the date fix below. Downstream data such as SDCO's parsed files must be regenerated.

### Ontology (`m150-onto.rdf`)

#### Added
- `owl:versionIRI` (`https://l-jamora.github.io/m150-onto/0.4.0`) and `owl:priorVersion` (`https://l-jamora.github.io/m150-onto/0.3.6`); `owl:versionInfo` bumped to 0.4.0.

#### Fixed
- German label of `Node` corrected from "Knote" to "Knoten" (closes #40).
- Object property `hasFunctionalStatus` renamed to `hasOperationalStatus`, since the underlying concept is called `OperationalStatus` (febf540, closes #31).
- `hasPipeSectionConnectingPipeStationingDirection` and `hasPipeSectionInspectionDirection` are no longer functional, because that would infer that `InFlowingDirection` and `AgainstFlowingDirection` are the same individual (febf540).

### OntoParser (`ontoparser/`)

#### Added
- Dynamic progress bar, startup banner and a log file written to `logs/` after each run (fd001cc); banner restyled to match the chatbot's rich-based look (e59b0c6, closes #37).

#### Fixed
- Inspection dates were lost for pipe (HI) inspections: `find("HI104") or find("KI104")` is always falsy for leaf elements, so the date and time never reached the individual name or label. Replaced with an explicit `None` check, and added a test.
- Case-insensitive search via the new `_search_case_insensitive` (804549d, closes #33).
- Site-specific RT tables (e.g. RT001 street codes) are skipped when materializing Reference individuals; only tables referenced by the mapping CSV are created (9c2a9e0, closes #35).
- Parser updated for the renamed geometry subclasses `Object` to `GeometryObject` and `Point` to `GeometryPoint` (b9779d4).

### Chatbot (`chatbot/`)

#### Added
- Local natural-language-to-SPARQL chatbot over an embedded pyoxigraph store, replacing the GraphDB Talk-to-Your-Graph attempt (c674922).
- OWL-RL reasoning via owlrl instead of hand-rolled materialization, auto-generated property reference in the prompt, predicate validation with "did you mean" retries, and an eval suite (9bb5e34).
- Terminal UI with mascot and auto-detected model name (58b4698).

#### Fixed
- Individual IRIs in generated queries are validated against the store, not just predicates (5f4a50c).

### Repository

#### Added
- `LICENSE` (CC BY 4.0, for ontology, documentation and data) and `LICENSE-CODE` (MIT, for code).
- README updated: layout, Chatbot, Related, Changelog and License sections.

#### Changed
- `catalog-v001.xml` reduced to the single mapping for `m150-onto.rdf`.
- `.gitignore` now excludes `xml/`, `xsd/`, `dwa/`, `logs/`, parsed output files, `.venv/` and `__pycache__/`.

---

## [0.3.6] — 2026-06-25

### Ontology (`m150-onto.rdf`)

#### Added
- `rdfs:range` axioms added to all remaining object properties, completing domain/range coverage across the ontology:
  - Person-ranged: `hasAssessor`, `hasClient`, `hasInspector`, `hasReporter`, `hasSiteManagement`
  - Organization-ranged: `hasCompany`
  - Media-ranged: `hasCameraSystemUsed` (CameraSystem), `hasVideoFilename` (VideoFile), `hasVideoStorageMedium`/`hasVideoStorageMediumName` (VideoStorageMedium), `hasImageName` (Photo), `hasNodeInspectionAmbientPhoto` (AmbientPhoto), `hasNodeInspectionDigitalPhotoName` (DigitalPhoto), `hasPhotoStorageMedium` (PhotoStorageMedium)
  - Reference-ranged: `hasBackflowPrevention`, `hasCleaning`, `hasCodingSystem`, `hasWeather`, `hasProcessingStatus`, `hasMeasurementValueType`, `hasNodeInspectionAmbientAir`, `hasNodeManholeShape`, `hasNodeConditionLocalizedRepair`, `hasPipeSectionConditionLocalizedRepair`, `hasInspectionReason`, `hasInspectionType`, `hasPipeSectionInspectionReferencePointStart`
  - Directionality-ranged: `hasPipeSectionInspectionDirection`, `hasPipeSectionConnectingPipeStationingDirection` (FlowingDirection), `hasOrientation` (Orientation)
  - SpatialEntity/InformationEntity-ranged: `hasStreetName` (Street), `hasDistrictName` (District), `hasTreatmentPlantNumber` (TreatmentPlant), `hasStreetCode`, `hasDistrictCode`, `hasMunicipalityCode`, `hasAreaCode`, `hasCatchmentAreaCode`
  - Role-ranged: `hasRole`
- `rdfs:range Component` added to `inspects` (was domain-only)
- `owl:SymmetricProperty` added to `connectedWith` (already `TransitiveProperty`; models undirected network reachability)
- Five new inverse object properties for navigational queries:
  - `isMaterialOf` (inverse of `hasMaterial`; domain Material, range Component)
  - `isSewerTypeOf` (inverse of `hasSewerType`; domain SewerType, range Component)
  - `isInspectorIn` (inverse of `hasInspector`; domain Person, range Inspection)
  - `isStreetOf` (inverse of `hasStreetName`; domain Street, range Component)
  - `isRoleOf` (inverse of `hasRole`; domain Role)

#### Fixed
- Removed `rdfs:domain owl:Thing` from 15 properties (`hasCoordinateSystem`, `hasDataStatus`, `hasElevationAccuracy`, `hasElevationSystem`, `hasFloodArea`, `hasFloodingFrequency`, `hasGeometryObjectType`, `hasMaterial`, `hasNodeStructureType`, `hasNodeType`, `hasPipeSectionType`, `hasSewerType`, `hasSewerUsage`, `hasSoilGroup`, `hasWaterProtectionZone`) — `owl:Thing` as domain is semantically vacuous under OWA and produces no useful inferences

---

## [0.3.5] — 2026-06-25

### Ontology (`m150-onto.rdf`)

#### Fixed
- `rdfs:range` axioms restored on 65 data properties using XSD types from `Scripts/dataproperties.csv` (resolves issues #27, #30). 14 properties that already carried a range (including `hasAssessmentDate`, `hasClassificationDate`, `hasReportDate` with `xsd:date`) were left untouched. Decimal-valued properties use `xsd:decimal` rather than `xsd:float` to match owlready2's default serialization.

### Scripts (`Scripts/`)

#### Added
- `dataproperties.csv`: authoritative mapping of 79 data properties to their XSD types, used as input for range assignment
- `5_add_datatype_property_ranges.py`: reads `dataproperties.csv` and inserts missing `rdfs:range` elements into the ontology RDF; skips properties that already have a range (with a warning); supports `--ontology`, `--csv`, `--output`, and `--dry-run` flags

---

## [0.3.4] — 2026-06-24

### Ontology (`m150-onto.rdf`)

#### Added
- `Person` and `Organization` superclasses for individuals representing people and companies
- `Role` superclass with named individuals `Client`, `Company`, `Inspector`, `SiteManager`, `Reporter`, `Assessor`
- Object properties `hasClient`, `hasCompany`, `hasInspector`, `hasSiteManagement`, `hasReporter`, `hasAssessor` (sub-properties of `hasInspectionData`)
- Object property `hasRole` linking `Person`/`Organization` individuals to their `Role`

### OntoParser (`ontoparser/`)

#### Added
- `_ROLE_ENTITY_PROPERTIES` dict: maps `hasClient`, `hasCompany`, `hasInspector`, `hasSiteManagement`, `hasReporter`, `hasAssessor` to `(entity class, Role individual)` pairs; creates a typed `Person` or `Organization` individual and asserts `hasRole` on it
- HI001/KI001, HI111/KI111, HI112/KI112, HI113/KI113, HI203/KI203, HZ203/KZ203, HI205/KI205 are now fully resolved to typed individuals instead of falling through to the `owl:Thing` free-text fallback

---

## [0.3.3] — 2026-06-24

### Ontology (`m150-onto.rdf`)

#### Added
- `Orientation` subclass under `Directionality`; named individuals `Clockwise` (GP102=`I`) and `CounterClockwise` (GP102=`G`) (issue #19)
- `CameraSystem`, `VideoFile`, `Photo`, `AmbientPhoto`, `DigitalPhoto` classes; individuals created per HI/KI006, HI/KI116, HZ/KZ009, KI118, KI122 values (issue #22)

#### Changed
- Node structure properties converted from `owl:ObjectProperty` to `owl:DatatypeProperty`: `hasNodeStructureHeight`, `hasNodeStructureLength`, `hasNodeStructureQuantity`, `hasNodeStructureWidth`
- Geometry properties converted to `owl:DatatypeProperty`: `hasEasting`, `hasNorthing`, `hasEastCoordinate`, `hasNorthCoordinate`, `hasHeight`, `hasGeometryObjectDesignation`, `hasGeometryPointDesignation` (issue #29)
- Measurement properties converted to `owl:DatatypeProperty`: `hasMeasurementStation`, `hasMeasurementValue`, `hasMeasurementUnit` (issue #29)

#### Fixed
- Ranges removed from several data properties temporarily due to float value conversion issue in the parser (issues #27, #30)

### OntoParser (`ontoparser/`)

#### Added
- `_NAMED_ENTITY_PROPERTIES` dict: maps object property names to their target ontology class, enabling typed individual creation for SpatialEntity/InformationEntity and media properties (e.g. `hasStreetName` → `Street`, `hasCameraSystemUsed` → `CameraSystem`, `hasImageName` → `Photo`)
- `_CODED_VALUE_INDIVIDUALS` dict: resolves coded XML values to pre-existing named individuals — HG008 (`hasPipeSectionConnectingPipeStationingDirection`): `I` → `InFlowingDirection`, `G` → `AgainstFlowingDirection`; HI101 (`hasPipeSectionInspectionDirection`): same; GP102 (`hasOrientation`): `I` → `Clockwise`, `G` → `CounterClockwise`

#### Fixed
- `_DATATYPE_PROPERTIES` frozenset extended to cover all newly converted `owl:DatatypeProperty` declarations: node structure, geometry, and measurement properties, plus sync with v0.3.1/v0.3.2 declarations
- CSV mapping: `hasPipeSectionConnectingPipePositioning` (HG009), all geometry (GO001, GP001, GP003–GP007), and all measurement (HM001–HM003) entries moved from object property column to data property column; GP102 (`hasOrientation`) remains in object property column

---

## [0.3.2] — 2026-06-18

### Ontology (`m150-onto.rdf`)

#### Added
- `SpatialEntity` class with subclasses `Street`, `District`, `TreatmentPlant` (issues #20, #26)
- `InformationEntity` class with subclasses `StreetCode`, `DistrictCode`, `MunicipalityCode`, `AreaCode`, `CatchmentAreaCode` (issue #26)
- `Directionality` class with subclass `FlowingDirection`; named individuals `InFlowingDirection` and `AgainstFlowingDirection` (issues #19, #26)
- Object properties `hasStreetName`, `hasStreetCode`, `hasDistrictName`, `hasDistrictCode`, `hasMunicipalityCode`, `hasAreaCode`, `hasCatchmentAreaCode`, `hasTreatmentPlantNumber` (sub-properties of `hasBasicData`)

#### Changed
- HG/KG basic data properties refactored from `owl:ObjectProperty` to `owl:DatatypeProperty`: `hasDesignation`, `hasAlternativeDesignation`, `hasYearOfConstruction`, `hasDepth`, `hasPipeSectionConnectingPipeStationing`, `hasPipeSectionConnectingPipePositioning`, `hasPipeSectionPipelineDesignation`, `hasPipeSectionProfileWidth/Height`, `hasPipeSectionLength/Gradient`, `hasPipeSectionPipeLength`, `hasPipeSectionSelfSupportingLining`, `hasPipeSectionWallThickness`, `hasNodeManholeLength/Width`, `hasNodeCoverWidth/Length`, `isNodeCoverBolted`, `hasNodeChannelWidth/Length`, `hasNodeNumberOfClimbingIrons`

---

## [0.3.1] — 2026-06-10

### Ontology (`m150-onto.rdf`)

#### Added
- Ranges added to all new data properties per DWA-M 150 standard (DWA-M 149-2/149-3 specific elements excluded)

#### Changed
- Inspection properties converted from `owl:ObjectProperty` to `owl:DatatypeProperty` (issue #23): `hasProjectNumber`, `hasInspectionNumber`, `hasProcessingNote`, `hasTemperature`, `hasWaterLevel`, maximum/evaluation/condition class properties, `hasRehabilitationRequirementNumber`, `hasAssessmentClass`, `hasPriority`, `hasNodeInspectionOperationalSafety`, `hasNodeInspectionCorrectCone`
- Condition properties converted to `owl:DatatypeProperty`: `hasConditionCode`, characterization/quantification fields, `hasLinearDamage`, positional and video counter fields, long-text fields, condition class fields, `hasPipeSectionConditionStation/Lining`, `hasNodeConditionDepth/ManholeArea`
- Super-properties renamed to resolve OWL punning issues (issue #24): super data properties separated from super object properties

### OntoParser (`ontoparser/`)

#### Changed
- Test `tests/test_object_data_properties.py` extended to validate both object and data property CSV columns against live RDF declarations
- CSV mapping: obsolete FD/RT element entries removed

---

## [0.3.0] — 2026-06-03

### Ontology (`m150-onto.rdf`)

#### Removed
- Super-property `hasFormatData` and its sub-properties (issue #16)
- Super-property `hasReferenceTableData` and its sub-properties (issue #15)

#### Changed
- Metamodel rework finalized; ontology structure aligned with M150-Onto metamodel spreadsheet

---

## [0.2.0] — 2026-05-27

Resolves the reasoner inference flaw from v0.1.0: `PipeSection` individuals were being classified as instances of their material class (e.g. inferred as `Concrete`) because `hasMaterial` held a string value. This release converts all `Reference` subclasses to named individuals and introduces typed object properties for all reference data, eliminating the category error.

### Ontology (`m150-onto.rdf`)

#### Added
- `Reference` subclasses (`Material`, `SewerType`, `Shape`, etc.) converted to named individuals via `Scripts/1_reference_subclasses_to_individuals.py`
- Object property pairs (`hasX` / `isXOf`) generated for all Reference-related properties via `Scripts/2_create_reference_object_properties.py`
- Reference individuals populated from DWA-M 150 reference table naming convention (e.g. `M150_RT105_B` = Beton/Concrete) via `Scripts/3_update_reference_table_individuals.py`
- Object property hierarchy restructured with super-properties (`hasBasicData`, `hasPipeSectionBasicData`, `hasNodeBasicData`, etc.) per the M150-Onto metamodel spreadsheet
- `hasPipeSectionTopNodeDesignation`, `hasPipeSectionBottomNodeDesignation`, `hasPipeSectionEndPointDesignation` for HG003, HG004, HG005
- `Scripts/4_add_property_characteristics.py`: idempotent bulk assignment of `owl:FunctionalProperty`, `owl:AsymmetricProperty`, `owl:IrreflexiveProperty` to all applicable object properties
- Date/datetime properties (`hasInspectionDateTime`, `hasReportDate`, `hasAssessmentDate`, `hasClassificationDate`) converted to `owl:DatatypeProperty`

#### Changed
- Individual Ontologies sub-folder removed; all definitions consolidated into single root `m150-onto.rdf`
- Base IRI consolidated to slash (`/`) namespace

### OntoParser (`ontoparser/`)

#### Added
- Initial implementation of `ontoparser/parser.py`: declarative CSV-driven parsing of HG, KG, HI, KI, HZ, KZ, GO, GP, KA, FD, RT XML elements
- `ontoparser/mapping_DWA-to-m150onto.csv`: DWA element code → OWL property mapping
- `tests/test_object_data_properties.py`: validates CSV object property column against live RDF declarations
- `CLAUDE.md` agent context file

---

## [0.1.0] — 2025-08-08

Initial working version of M150-Onto. Contains a known logical flaw: the OWL reasoner infers that `PipeSection` individuals are instances of their material class (e.g. classified as `Concrete`) because `hasMaterial` is modelled as a plain datatype assertion. This is resolved in v0.2.0.

### Added
- Core ontology class hierarchy: `Component` (`PipeSection`, `Node`), `Report` (`Inspection`, `Condition`), `Reference`, `Geometry` (`Object`, `Point`)
- Ontology documentation annotations (DCMI, VANN, Bibo metadata) following Widoco best practices
- Experimental OntoParser prototype: pipe section, inspection, measurement, condition, geometry, and node structure parsing
- `NodeStructureComponent` class; KA records as separate `NodeStructureData` individuals
- Geometry Object and Point individual creation for both pipe sections and nodes

---

## [0.0.1] — 2025-04-01

### Added
- Initial commit: base ontology structure and project scaffolding
