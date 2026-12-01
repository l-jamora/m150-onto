#!/usr/bin/env python3
"""
Add an English rdfs:comment to every class, object property, datatype property
and annotation property in the m150-onto namespace that has neither an
rdfs:comment nor a skos:definition.

The text is composed only from the ontology itself: labels, local names,
superclass / subproperty, domain, range, inverse, characteristics, rdfs:isDefinedBy
and the DWA-M 150 field codes already listed in ontoparser/mapping_DWA-to-m150onto.csv.
No sentence of the (copyrighted) standard is read or reproduced. Existing
comments are never overwritten, so the script is idempotent.

The RDF/XML is edited as text (comment elements are inserted into the existing
entity elements) so the Protege-style serialization and the diff stay intact.

Usage:
    python Scripts/6_generate_definitions.py [--ontology m150-onto.rdf] [--dry-run]
"""

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, URIRef, XSD
from rdflib.namespace import SKOS

NS = "https://l-jamora.github.io/m150-onto#"
SCRIPT_DIR = Path(__file__).parent
DEFAULT_ONTOLOGY = SCRIPT_DIR.parent / "m150-onto.rdf"
MAPPING_CSV = SCRIPT_DIR.parent / "ontoparser" / "mapping_DWA-to-m150onto.csv"
KINDS = {
    OWL.Class: "class",
    OWL.ObjectProperty: "object property",
    OWL.DatatypeProperty: "datatype property",
    OWL.AnnotationProperty: "annotation property",
}
CHARACTERISTICS = {
    OWL.FunctionalProperty: "functional (at most one value per subject)",
    OWL.AsymmetricProperty: "asymmetric",
    OWL.IrreflexiveProperty: "irreflexive",
    OWL.SymmetricProperty: "symmetric",
    OWL.TransitiveProperty: "transitive",
}


def local(iri) -> str:
    return str(iri).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def words(name: str) -> str:
    """CamelCase local name to lower-case words; keeps abbreviations such as 'XML'."""
    parts = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", name).split()
    return " ".join(w if w.isupper() and len(w) > 1 else w.lower() for w in parts)


def article(noun: str) -> str:
    return ("an " if noun[:1] in "aeiou" else "a ") + noun


def join(items) -> str:
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def field_codes() -> dict:
    codes = defaultdict(list)
    with MAPPING_CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            code = row["DWA Element Code"].strip()
            for col in ("Corresponding Ontology Object Property", "Corresponding Ontology Data Property"):
                name = row[col].strip()
                if name and not name.startswith("Annotation:") and code not in codes[name]:
                    codes[name].append(code)
    return codes


class Composer:
    def __init__(self, g: Graph):
        self.g, self.codes = g, field_codes()

    def label(self, x) -> str:
        if isinstance(x, URIRef) and str(x).startswith(str(XSD)):
            return "xsd:" + local(x)
        for lang in ("en", None):
            for o in self.g.objects(x, RDFS.label):
                if lang is None or getattr(o, "language", None) == lang:
                    return str(o)
        return words(local(x))

    def noun(self, x) -> str:
        lab = self.label(x)
        return article(lab.lower() if lab[1:].islower() else lab)

    def inherited(self, prop, pred):
        seen = set()
        while prop is not None and prop not in seen:
            seen.add(prop)
            v = self.g.value(prop, pred)
            if v is not None:
                return v
            prop = next((p for p in self.g.objects(prop, RDFS.subPropertyOf) if isinstance(p, URIRef)), None)
        return None

    def field_sentence(self, name: str) -> str:
        c = self.codes.get(name)
        if not c:
            return ""
        return f" It corresponds to DWA-M 150 {'field' if len(c) == 1 else 'fields'} {join(c)}."

    def cls(self, c) -> str:
        g = self.g
        label = self.label(c)
        parents = sorted(self.label(p) for p in g.objects(c, RDFS.subClassOf) if isinstance(p, URIRef))
        subs = sorted(self.label(s) for s in g.subjects(RDFS.subClassOf, c) if isinstance(s, URIRef))
        text = f"Class representing {article(label.lower()) if label[1:].islower() else label}"
        if parents:
            text += f", a kind of {join(p.lower() if p[1:].islower() else p for p in parents)}"
        text += "."
        used = sorted(local(p) for p in g.subjects(RDFS.range, c) if str(p).startswith(NS))
        if used:
            text += f" It is the range of {join(used[:4])}" + (f" and {len(used) - 4} more properties." if len(used) > 4 else ".")
        if subs:
            shown = [s.lower() if s[1:].islower() else s for s in subs[:6]]
            text += f" Its subclasses are {join(shown)}" + (f" and {len(subs) - 6} more." if len(subs) > 6 else ".")
        by = g.value(c, RDFS.isDefinedBy)
        if by is not None:
            text += f" Defined by {by}."
        dis = sorted(self.label(d) for d in g.objects(c, OWL.disjointWith))
        if dis:
            text += f" Disjoint with {join(dis)}."
        return text

    def prop(self, p, kind: str) -> str:
        g = self.g
        name = local(p)
        dom, rng = self.inherited(p, RDFS.domain), self.inherited(p, RDFS.range)
        subject = self.noun(dom) if dom is not None else "an individual"
        if kind == "object property":
            target = self.noun(rng) if rng is not None else (
                "its " + words(re.sub("^(has|is)", "", name)) if name.startswith("has") else "another individual")
            text = f"Object property relating {subject} to {target}."
        else:
            vt = f"of type {self.label(rng)}" if rng is not None else "as a literal"
            text = f"Datatype property giving {subject} its {words(re.sub('^has', '', name))} as a value {vt}."
        subs = sorted(self.label(x) if g.value(x, RDFS.label) else local(x)
                      for x in g.objects(p, RDFS.subPropertyOf) if isinstance(x, URIRef) and str(x).startswith(NS))
        if subs:
            text += f" Subproperty of {join(subs)}."
        inv = sorted(local(x) for x in list(g.objects(p, OWL.inverseOf)) + list(g.subjects(OWL.inverseOf, p)))
        if inv:
            text += f" Inverse of {join(inv)}."
        eq = sorted(local(x) for x in g.objects(p, OWL.equivalentProperty))
        if eq:
            text += f" Equivalent to {join(eq)}."
        ch = [d for t, d in CHARACTERISTICS.items() if (p, RDF.type, t) in g]
        if ch:
            text += f" Characteristics: {join(ch)}."
        return text + self.field_sentence(name)


def insert_comment(text: str, iri: str, comment: str) -> tuple[str, bool]:
    m = re.search(r'<owl:(\w+) rdf:about="' + re.escape(iri) + r'"(/?)>', text)
    if not m:
        return text, False
    tag, element = m.group(1), f'<rdfs:comment xml:lang="en">{esc(comment)}</rdfs:comment>'
    if m.group(2):  # self-closing
        new = f'<owl:{tag} rdf:about="{iri}">\n            {element}\n        </owl:{tag}>'
        return text[: m.start()] + new + text[m.end():], True
    end = text.index(f"</owl:{tag}>", m.end())
    body = text[m.end(): end]
    anchor = re.search(r"\n(\s*)<(rdfs:isDefinedBy|rdfs:label|vann:usageNote)\b", body)
    if anchor:
        pos = m.end() + anchor.start() + 1
        return text[:pos] + f"{anchor.group(1)}{element}\n" + text[pos:], True
    pos = text.rindex("\n", m.end(), end) + 1 if "\n" in body else end
    return text[:pos] + f"        {element}\n" + text[pos:], True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ontology", default=str(DEFAULT_ONTOLOGY))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    path = Path(args.ontology)
    text = path.read_text(encoding="utf-8")
    g = Graph()
    g.parse(data=text, format="xml")
    comp = Composer(g)
    counts, written = defaultdict(int), []
    for rdf_type, kind in KINDS.items():
        for s in sorted(g.subjects(RDF.type, rdf_type)):
            if not str(s).startswith(NS) or g.value(s, RDFS.comment) or g.value(s, SKOS.definition):
                continue
            comment = comp.cls(s) if kind == "class" else comp.prop(s, kind)
            text, ok = insert_comment(text, str(s), comment)
            if ok:
                counts[kind] += 1
                written.append((kind, local(s), comment))
    for kind, name, comment in written:
        if args.dry_run:
            print(f"{kind}\t{name}\t{comment}")
    print(f"{'[dry-run] would add' if args.dry_run else 'Added'} {sum(counts.values())} comments: {dict(counts)}")
    if not args.dry_run and written:
        path.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
