"""Every property the parser fills for a DWA record type must have a domain that fits that record's class,
and the record-link properties must stay outside the *Data grouping properties (rdflib only)."""
import csv
from pathlib import Path

import pytest
from rdflib import Graph, RDFS, URIRef

REPO_ROOT = Path(__file__).parent.parent
CSV_PATH = REPO_ROOT / "ontoparser" / "mapping_DWA-to-m150onto.csv"
RDF_PATH = REPO_ROOT / "m150-onto.rdf"
NS = "https://l-jamora.github.io/m150-onto#"

RECORD_CLASS = {
    "HG": "PipeSection", "KG": "Node", "GO": "GeometryObject", "GP": "GeometryPoint",
    "HI": "InspectionReport", "KI": "InspectionReport", "HZ": "ConditionReport", "KZ": "ConditionReport",
    "HM": "Measurement", "KA": "NodeStructure", "FD": "FormatData",
}
LINK_PROPERTIES = ("hasGeometryObject", "hasGeometryPoint", "hasMeasurement", "hasNodeStructure")


@pytest.fixture(scope="module")
def graph():
    g = Graph()
    g.parse(RDF_PATH, format="xml")
    return g


def _supers(g, prop):
    """All properties above `prop` via rdfs:subPropertyOf, including itself."""
    seen, todo = set(), [prop]
    while todo:
        p = todo.pop()
        if p not in seen:
            seen.add(p)
            todo.extend(g.objects(p, RDFS.subPropertyOf))
    return seen


def _ancestors(g, cls):
    seen, todo = set(), [cls]
    while todo:
        c = todo.pop()
        if c not in seen:
            seen.add(c)
            todo.extend(o for o in g.objects(c, RDFS.subClassOf) if isinstance(o, URIRef))
    return seen


def _csv_rows():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            code = row["DWA Element Code"].strip()
            for col in ("Corresponding Ontology Object Property", "Corresponding Ontology Data Property"):
                prop = row[col].strip()
                if prop and not prop.startswith("Annotation:") and code[:2] in RECORD_CLASS:
                    yield code, prop


def test_csv_properties_have_a_domain_that_fits_their_record(graph):
    problems = []
    for code, prop in _csv_rows():
        record = URIRef(NS + RECORD_CLASS[code[:2]])
        allowed = _ancestors(graph, record)
        domains = {d for p in _supers(graph, URIRef(NS + prop)) for d in graph.objects(p, RDFS.domain)}
        if not domains:
            problems.append(f"{code} {prop}: no own or inherited domain")
        elif not domains <= allowed:
            bad = sorted(str(d).replace(NS, "") for d in domains - allowed)
            problems.append(f"{code} {prop}: domain {bad} is not {RECORD_CLASS[code[:2]]} or a superclass")
    assert not problems, "\n".join(problems)


def test_link_properties_are_not_under_a_data_group(graph):
    for name in LINK_PROPERTIES:
        supers = {str(p).replace(NS, "") for p in _supers(graph, URIRef(NS + name))}
        assert not {s for s in supers if s.endswith("Data") or s.endswith("DataProperty")}, f"{name} is under a *Data group: {supers}"
