"""Verify an evidence graph, then execute a batch of graph queries."""
import json
import argparse
from pathlib import Path

def indexed(rows):
    d={}
    for r in rows:
        key=r["id"]
        if not key or key in d: raise ValueError(f"Missing or duplicate ID: {key!r}")
        d[key]=r
    return d

def evidence(row,corpus):
    sources=set()
    if not row["evidence"]: raise ValueError(f"No evidence: {row['id']}")
    for e in row["evidence"]:
        s,p,q=(e[k] for k in ("source_id","paragraph_id","quote"))
        if not q.strip() or q not in corpus[s][p]: raise ValueError(f"Quote mismatch: {s}/{p}")
        sources.add(s)
    return sources

def run(corpus,g,queries):
    nodes=indexed(g["nodes"])
    edges=indexed(g["edges"])
    mentions={k:evidence(v,corpus) for k,v in nodes.items()}
    for k,e in edges.items():
        sources=evidence(e,corpus)
        if e["subject"] not in nodes or e["object"] not in nodes: raise ValueError(f"Dangling endpoint: {k}")
        if sources!={e["source_id"]}: raise ValueError(f"Mixed paper attribution: {k}")
        if any(e["source_id"] not in mentions[n] for n in (e["subject"],e["object"])):
            raise ValueError(f"Endpoint lacks same-paper evidence: {k}")
        if not all(e[f].strip() for f in ("relation","scope","basis")): raise ValueError(f"Incomplete edge: {k}")
    for a in g.get("alignment",[]):
        if a["decision"] not in ("shared_concept","distinct","unresolved") or not a["reason"].strip(): raise ValueError("Invalid alignment")
        if any(n not in nodes for n in a["nodes"]): raise ValueError("Unknown alignment node")
        endpoints = a["nodes"]
        if len(endpoints) != 2 or endpoints[0] == endpoints[1]:
            raise ValueError("Alignment requires two different nodes")
        evidence(a, corpus)
        # A shorter quote may identify the same mention inside a stored sentence.
        def supported_sources(node_id):
            return {item["source_id"] for item in a["evidence"]
                    for mention in nodes[node_id]["evidence"]
                    if item["source_id"] == mention["source_id"]
                    and item["paragraph_id"] == mention["paragraph_id"]
                    and (mention["quote"] in item["quote"] or item["quote"] in mention["quote"])}
        left, right = map(supported_sources, endpoints)
        if not any(x != y for x in left for y in right):
            raise ValueError("Alignment lacks evidence for both nodes in different papers")
    answers=[]
    for q in queries:
        mode=q["mode"]
        if mode=="alignment":
            matches=[a for a in g.get("alignment",[]) if not q.get("decision") or a["decision"]==q["decision"]]
            ids={n for a in matches for n in a["nodes"]}
            hits=[]
        elif mode=="edges":
            matches=[]
            filters=q["where"]
            if not filters or set(filters)-{"subject","object","source_id","relation","basis","scope"}: raise ValueError("Invalid edge filter")
            hits=[e for e in edges.values() if all(e[k]==v for k,v in filters.items())]
            ids={e[k] for e in hits for k in ("subject","object")}
        else: raise ValueError(f"Unknown query mode {mode}")
        answers.append({"question":q["question"],"query":q,"status":"matched" if matches or hits else "no_supported_match","nodes":[nodes[n] for n in sorted(ids)],"edges":hits,"alignment":matches})
    return answers

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for field in ("corpus","graph","queries","output"): p.add_argument(field,type=Path)
    args=p.parse_args()
    load=lambda path:json.loads(path.read_text(encoding="utf-8-sig"))
    answers=run(load(args.corpus),load(args.graph),load(args.queries))
    args.output.write_text(json.dumps(answers,ensure_ascii=False,indent=2),encoding="utf-8")
