"""Every XML record must become its own individual, with a valid IRI (issues #45, #46).

Runs the parser in a subprocess: owlready2's default World is process-global, so an in-process
run would share individuals with the other test modules.
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
import rdflib
from rdflib.namespace import RDF

REPO_ROOT = Path(__file__).parent.parent
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "record_collisions.xml"
NS = "https://l-jamora.github.io/m150-onto#"

# XML record tag -> class of the individual minted for it
TAG_CLASS = {
    "HG": "PipeSection", "GO": "GeometryObject", "GP": "GeometryPoint",
    "HI": "InspectionReport", "KI": "InspectionReport",
    "HZ": "ConditionReport", "KZ": "ConditionReport",
}


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    out = tmp_path_factory.mktemp("uniqueness") / "out.rdf"
    proc = subprocess.run(
        [sys.executable, "-m", "ontoparser.parser", "--input", str(FIXTURE), "--output", str(out)],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    graph = rdflib.Graph()
    graph.parse(str(out), format="xml")
    return graph, proc.stdout + proc.stderr


def test_every_record_becomes_one_individual(run):
    graph, log = run
    root = ET.parse(FIXTURE).getroot()
    expected = Counter()
    for tag, cls in TAG_CLASS.items():
        expected[cls] += sum(1 for _ in root.iter(tag))
    for cls, n in expected.items():
        assert len(set(graph.subjects(RDF.type, rdflib.URIRef(NS + cls)))) == n, cls
    assert "individuals created" not in log  # the parser's own count check stayed silent


def test_parsed_iris_are_valid(run):
    graph, log = run
    names = {str(s)[len(NS):] for s in graph.subjects() if str(s).startswith(NS + "PARSED_")}
    assert names
    assert all(re.fullmatch(r"[A-Za-z0-9_]+", n) for n in names), sorted(names)
    assert "PARSED_M150_RT110_TOWN_X_DEPT_1_PLACEHOLDER" in names
    assert "does not look like a valid URI" not in log


def test_unique_names_keep_their_iri_and_collisions_get_a_suffix(run):
    graph, _ = run
    names = {str(s)[len(NS):] for s in graph.subjects() if str(s).startswith(NS + "PARSED_")}
    # same code at the same station: the first keeps the unsuffixed name
    assert {"PARSED_Condition_P100_12_5_BAH", "PARSED_Condition_P100_12_5_BAH_2"} <= names
    assert "PARSED_Condition_P100_NoStation_BDB" in names
    assert {"PARSED_Inspection_P200", "PARSED_Inspection_P200_2"} <= names
    assert {"PARSED_PipeSection_P100", "PARSED_PipeSection_P100_2"} <= names
    assert {"PARSED_Condition_N1_1_0_DAB", "PARSED_Condition_N1_1_0_DAB_2"} <= names
    # a node referenced by a pipe before its KG record is the same node, not a collision
    assert "PARSED_Node_N1" in names and "PARSED_Node_N1_2" not in names
