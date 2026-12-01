import re
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, SKOS, VANN

REPO_ROOT = Path(__file__).parent.parent
NS = "https://l-jamora.github.io/m150-onto#"
ONTOLOGY = URIRef("https://l-jamora.github.io/m150-onto")
BIBO = "http://purl.org/ontology/bibo/"


def _graph() -> Graph:
    g = Graph()
    g.parse(REPO_ROOT / "m150-onto.rdf", format="xml")
    return g


def test_ontology_has_fair_metadata():
    g = _graph()
    for p in ("title", "description", "creator", "contributor", "license", "created",
              "modified", "issued", "publisher", "source", "bibliographicCitation"):
        assert (ONTOLOGY, DCTERMS[p], None) in g, f"owl:Ontology lacks dcterms:{p}"
    assert (ONTOLOGY, URIRef(BIBO + "status"), None) in g
    assert (ONTOLOGY, VANN.preferredNamespacePrefix, Literal("m150onto")) in g
    assert str(g.value(ONTOLOGY, URIRef(BIBO + "doi"))).startswith("10.5281/zenodo.")
    assert (ONTOLOGY, URIRef("http://xmlns.com/foaf/0.1/logo"), None) in g


def test_version_matches_citation_cff():
    g = _graph()
    cff = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    version = re.search(r"^version:\s*(\S+)", cff, re.M).group(1)
    assert str(g.value(ONTOLOGY, OWL.versionInfo)) == version
    assert str(g.value(ONTOLOGY, OWL.versionIRI)).endswith("/" + version)


def test_every_term_has_a_description():
    g = _graph()
    types = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)
    missing = sorted(
        str(s) for t in types for s in g.subjects(RDF.type, t)
        if str(s).startswith(NS) and not (g.value(s, RDFS.comment) or g.value(s, SKOS.definition))
    )
    assert not missing, f"terms without rdfs:comment or skos:definition: {missing[:10]}"


def test_every_class_and_property_has_an_english_label():
    g = _graph()
    types = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
    missing = sorted(
        str(s) for t in types for s in g.subjects(RDF.type, t)
        if str(s).startswith(NS) and not any(o.language == "en" for o in g.objects(s, RDFS.label))
    )
    assert not missing, f"terms without English rdfs:label: {missing[:10]}"
