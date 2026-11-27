"""Step 2 - snapshot -> knowledge graph (Task 1).

Reads data/snapshot/*.json (OpenAlex records, already cached) and writes:
    graph/graph.ttl     the saved graph (commit this)
    graph/nodes.csv     vertices, for a quick look
    graph/edges.csv     citations, for a quick look
    graph/stats.json    counts + the derivation record

No text is read here: every fact comes from a structured field of an OpenAlex
record. Task 2 is what adds anything read from a sentence.
"""
import csv
import hashlib
import json
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
import paths as P
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import cite  # noqa: E402,F401  (this puts the local pylibs/ on sys.path first)
from cite import CITO  # noqa: E402
from rdflib import Graph, Literal, Namespace, URIRef  # noqa: E402
from rdflib.namespace import RDF, XSD, SKOS  # noqa: E402

MAP = Namespace("https://example.org/mapeg/")
SNAP = P.snapshot_dir()
OUT = P.graph_dir()
VERSION = "02_graph.py v1.0"

CORE, ADJACENT = 0.40, 0.001


def load():
    seeds, refs = [], {}
    for p in sorted(SNAP.glob("seed_*.json")):
        seeds.append(json.loads(p.read_text(encoding="utf-8")))
    for p in sorted(SNAP.glob("refs_*.json")):
        for w in json.loads(p.read_text(encoding="utf-8"))["results"]:
            refs[w["id"]] = w
    return seeds, refs


def topics(w):
    return {t["id"]: (t["display_name"], float(t.get("score") or 0)) for t in (w.get("topics") or [])}


def overlap(seed, ref):
    a, b = topics(seed), topics(ref)
    shared = set(a) & set(b)
    return round(max((a[k][1] * b[k][1] for k in shared), default=0.0), 4), len(shared)


def band(v):
    return "core" if v >= CORE else ("adjacent" if v >= ADJACENT else "borrowed")


def main():
    seeds, refs = load()
    g = Graph()
    g.bind("mapeg", MAP)
    g.bind("cito", CITO)
    g.bind("skos", SKOS)

    works = {}
    for w in seeds + list(refs.values()):
        works[w["id"]] = w

    topic_nodes = {}
    assignments = 0
    for wid, w in works.items():
        s = URIRef(wid)
        g.add((s, RDF.type, MAP.Work))
        g.add((s, SKOS.prefLabel, Literal((w.get("display_name") or wid)[:300])))
        if w.get("publication_year"):
            g.add((s, MAP.year, Literal(int(w["publication_year"]), datatype=XSD.gYear)))
        g.add((s, MAP.citedBy, Literal(int(w.get("cited_by_count") or 0), datatype=XSD.integer)))
        g.add((s, MAP.retracted, Literal(bool(w.get("is_retracted")), datatype=XSD.boolean)))
        src = ((w.get("primary_location") or {}).get("source") or {})
        if src.get("display_name"):
            g.add((s, MAP.venue, Literal(src["display_name"][:200])))
        if src.get("id"):
            g.add((s, MAP.venueId, URIRef(src["id"])))
        if src.get("type"):
            g.add((s, MAP.venueType, Literal(src["type"])))
        for tid, (label, score) in topics(w).items():
            t = URIRef(tid)
            topic_nodes[tid] = label
            g.add((t, RDF.type, MAP.Topic))
            g.add((t, SKOS.prefLabel, Literal(label[:200])))
            # A score belongs to the (work, topic) PAIR, not to the work and not to
            # the topic. Two parallel lists would lose that pairing: RDF has no order,
            # so "the third score goes with the third topic" is not a fact anyone
            # could defend. Hence one node per assignment.
            ta = URIRef("https://example.org/mapeg/topic-assignment/" + hashlib.sha1(
                (wid + "|" + tid).encode()).hexdigest()[:12])
            g.add((s, MAP.hasTopicAssignment, ta))
            top = (w.get("topics") or [{}])[0]
            fld = (top.get("field") or {}).get("display_name")
            if fld:
                g.add((s, MAP.field, Literal(fld)))
            g.add((ta, RDF.type, MAP.TopicAssignment))
            g.add((ta, MAP.topic, t))
            g.add((ta, MAP.score, Literal(score, datatype=XSD.decimal)))
            assignments += 1

    # reified citation acts, typed with CiTO, carrying the computed distance.
    # Every citation whose two ends are both in the corpus becomes a node, so the
    # ring is a real network (seed -> references and references <-> references),
    # not a star. Anything pointing outside the corpus stays a plain count.
    rows, cited_ids, cites_total, outside = [], set(), 0, 0
    for citing in works.values():
        for rid in (citing.get("referenced_works") or []):
            if rid not in works:
                outside += 1
                continue
            cid = "https://example.org/mapeg/citation/" + hashlib.sha1(
                (citing["id"] + "|" + rid).encode()).hexdigest()[:12]
            c = URIRef(cid)
            g.add((c, RDF.type, MAP.Citation))
            g.add((c, RDF.type, CITO.Citation))
            g.add((c, CITO.hasCitingEntity, URIRef(citing["id"])))
            g.add((c, CITO.hasCitedEntity, URIRef(rid)))
            g.add((c, CITO.hasCitationCharacterization, CITO.cites))
            ov, shared = overlap(citing, works[rid])
            g.add((c, MAP.topicOverlap, Literal(ov, datatype=XSD.decimal)))
            g.add((c, MAP.band, Literal(band(ov))))
            g.add((c, MAP.sharedTopics, Literal(shared, datatype=XSD.integer)))
            g.add((c, MAP.derivation,
                   Literal("max over shared OpenAlex topics of (citing score x cited score); "
                           "band: >=%.2f core, >0 adjacent, 0 borrowed. %s" % (CORE, VERSION))))
            cites_total += 1
            cited_ids.add(rid)
            rows.append(dict(citation=cid, citing=citing["id"], cited=rid,
                             overlap=ov, band=band(ov), shared_topics=shared,
                             cited_label=(works[rid].get("display_name") or "")[:120],
                             resolved="true"))

    OUT.mkdir(parents=True, exist_ok=True)
    ttl = OUT / "graph.ttl"
    g.serialize(destination=str(ttl), format="turtle")

    with (OUT / "edges.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    with (OUT / "nodes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "type", "label", "year", "citedBy", "retracted"])
        for wid, rec in works.items():
            w.writerow([wid, "Work", (rec.get("display_name") or "")[:120],
                        rec.get("publication_year"), rec.get("cited_by_count"),
                        rec.get("is_retracted")])
        for tid, label in topic_nodes.items():
            w.writerow([tid, "Topic", label[:120], "", "", ""])

    stats = dict(
        works=len(works), topics=len(topic_nodes), topicAssignments=assignments,
        citations=cites_total,
        triples=len(g), distinct_cited=len(cited_ids),
        core=sum(1 for r in rows if r["band"] == "core"),
        adjacent=sum(1 for r in rows if r["band"] == "adjacent"),
        borrowed=sum(1 for r in rows if r["band"] == "borrowed"),
        outside_corpus_refs=outside,
        retracted_works=sum(1 for w in works.values() if w.get("is_retracted")),
        no_abstract=sum(1 for w in works.values() if not w.get("abstract_inverted_index")),
        graph_sha1=hashlib.sha1(ttl.read_bytes()).hexdigest()[:16],
        built_by=VERSION,
    )
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")

    print("graph   : %d works, %d topics (%d assignments), %d citations, %d triples"
          % (stats["works"], stats["topics"], stats["topicAssignments"],
             stats["citations"], stats["triples"]))
    print("bands   : core %d / adjacent %d / borrowed %d   (references outside the corpus: %d)"
          % (stats["core"], stats["adjacent"], stats["borrowed"], stats["outside_corpus_refs"]))
    print("written : graph/graph.ttl (%d bytes), nodes.csv, edges.csv, stats.json"
          % ttl.stat().st_size)


if __name__ == "__main__":
    main()
