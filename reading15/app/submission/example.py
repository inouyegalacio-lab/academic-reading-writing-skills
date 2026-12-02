"""Synthetic example. Writes example files into the current working directory."""
import json
from pathlib import Path
from query import run

def fixture():
    corpus={}
    nodes=[]
    edges=[]
    evidence=[]
    for s,material in (("A","glass"),("B","steel")):
        text=f"The {material} sensor measured drift."
        corpus[s]={"J1":text}
        ev={"source_id":s,"paragraph_id":"J1","quote":text}
        evidence.append(ev)
        nodes.append({"id":s+"1","type":"sample","label":material+" sensor","aliases":["sensor"],"evidence":[ev]})
        edges.append({"id":s+"e","source_id":s,"subject":s+"1","object":"drift","relation":"measures","scope":material+" sensor","basis":"direct","evidence":[ev]})
    nodes.append({"id":"drift","label":"drift","type":"metric","evidence":evidence})
    graph={"nodes":nodes,"edges":edges,"alignment":[{"id":"a1","nodes":["A1","B1"],"decision":"distinct","reason":"The sensors have different materials and belong to separate experiments.","evidence":evidence}]}
    queries=[{"question":f"What does the {s} sensor measure?","mode":"edges","where":{"subject":s+"1","source_id":s}} for s in corpus]
    queries.append({"question":"Which sensor mentions remain distinct?","mode":"alignment","decision":"distinct"})
    return corpus,graph,queries

if __name__=="__main__":
    c,g,q=fixture()
    for name,obj in zip(("corpus","graph","queries","answers"),(c,g,q,run(c,g,q))):
        Path("example-"+name+".json").write_text(json.dumps(obj,indent=2),encoding="utf-8")
