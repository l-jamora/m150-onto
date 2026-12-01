#!/usr/bin/env python3
"""
Add an English rdfs:label to every class, object property, datatype property and
named individual in the m150-onto namespace that has no English rdfs:label.

The label is derived only from the entity's local name (camelCase and digits are
split into lower-case words, e.g. hasPipeSectionTopNodeDesignation -> "has pipe
section top node designation"). Nothing is read from the (copyrighted) standard.
Existing labels, German ones included, are never changed, so the script is idempotent.

The RDF/XML is edited as text (the label element is inserted as the last child of
the existing entity element) so the Protege-style serialization and the diff stay intact.

Usage:
    python Scripts/7_generate_labels.py [--ontology m150-onto.rdf] [--dry-run]
"""

import argparse
import re
from collections import defaultdict
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph

NS = "https://l-jamora.github.io/m150-onto#"
DEFAULT_ONTOLOGY = Path(__file__).parent.parent / "m150-onto.rdf"
KINDS = {
    OWL.Class: "class",
    OWL.ObjectProperty: "object property",
    OWL.DatatypeProperty: "datatype property",
    OWL.NamedIndividual: "named individual",
}
ACRONYMS = {"id", "xml", "gps", "url", "uri", "dwa"}  # shortcut: extend if a new acronym appears


def words(name: str) -> str:
    """camelCase / digits to lower-case words; keeps all-caps runs together (HG101 -> 'hg 101')."""
    parts = re.sub(r"(?<=[a-z])(?=[A-Z0-9])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[0-9])(?=[A-Za-z])", " ", name)
    return " ".join(w.upper() if w.lower() in ACRONYMS else w.lower() for w in re.split(r"[\s_]+", parts) if w)


def insert_label(text: str, iri: str, label: str) -> tuple[str, bool]:
    m = re.search(r'<owl:(\w+) rdf:about="' + re.escape(iri) + r'"(/?)>', text)
    if not m:
        return text, False
    tag, element = m.group(1), f'<rdfs:label xml:lang="en">{label}</rdfs:label>'
    if m.group(2):  # self-closing
        new = f'<owl:{tag} rdf:about="{iri}">\n            {element}\n        </owl:{tag}>'
        return text[: m.start()] + new + text[m.end():], True
    end = text.index(f"</owl:{tag}>", m.end())
    pos = text.rindex("\n", m.end(), end) + 1  # start of the closing-tag line
    return text[:pos] + f"            {element}\n" + text[pos:], True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ontology", default=str(DEFAULT_ONTOLOGY))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    path = Path(args.ontology)
    text = path.read_text(encoding="utf-8")
    g = Graph()
    g.parse(data=text, format="xml")
    counts, written = defaultdict(int), []
    done = set()
    for rdf_type, kind in KINDS.items():
        for s in sorted(g.subjects(RDF.type, rdf_type)):
            if not str(s).startswith(NS) or s in done:
                continue
            if any(getattr(o, "language", None) == "en" for o in g.objects(s, RDFS.label)):
                continue
            done.add(s)
            label = words(str(s)[len(NS):])
            text, ok = insert_label(text, str(s), label)
            if ok:
                counts[kind] += 1
                written.append((kind, str(s)[len(NS):], label))
    if args.dry_run:
        for row in written:
            print("\t".join(row))
    print(f"{'[dry-run] would add' if args.dry_run else 'Added'} {sum(counts.values())} labels: {dict(counts)}")
    if not args.dry_run and written:
        path.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
