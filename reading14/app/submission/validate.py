"""Validator for the exporter N-Quads subset (IRI or plain string objects)."""
import json
import re
from export import NP,RDF,PROV,V,DCT

IRI=r'<([^<>\s]+)>'
PAT=re.compile(IRI+r' '+IRI+r' (<[^<>\s]+>|"(?:[^"\\]|\\.)*") '+IRI+r' \.')

def validate(text,sources):
    graphs={}
    for n,line in enumerate(text.splitlines(),1):
        m=PAT.fullmatch(line)
        if not m:raise ValueError(f"Unsupported N-Quad at line {n}")
        s,p,o,g=m.groups()
        graphs.setdefault(g,[]).append((s,p,o))
    used=set(); evidence=0
    def objects(g,s,p):
        return [v for subj,pred,v in graphs[g] if (subj,pred)==(s,p)]
    def one(g,s,p,iri=False):
        vs=objects(g,s,p)
        if len(vs)!=1:raise ValueError(f"Expected exactly one {p} for {s}")
        v=vs[0]
        if iri and not v.startswith("<"):raise ValueError("IRI required")
        return v[1:-1] if iri else json.loads(v)
    for head,rows in graphs.items():
        roots=[s for s,p,o in rows if p==RDF+"type" and o=="<"+NP+"Nanopublication>"]
        for root in roots:
            a,p,i=[one(head,root,NP+"has"+k,True) for k in ("Assertion","Provenance","PublicationInfo")]
            group={a,p,i,head}
            if len(group)!=4 or not group<=graphs.keys() or used&group:raise ValueError("Missing, shared or overlapping named graph")
            used.update(group)
            claims = {subj for subj,pred,_ in graphs[a] if pred == V+"statement"}
            if len(claims) != 1:
                raise ValueError("Expected one claim per assertion graph")
            claim = next(iter(claims))
            for field in ("subject","object","statement","scope"):
                if not one(a,claim,V+field).strip():
                    raise ValueError("Empty assertion field: "+field)
            one(a,claim,V+"relation",True)
            one(i,root,V+"recordId")
            doc=one(p,a,PROV+"wasDerivedFrom",True)
            ids=[json.loads(x) for x in objects(p,doc,DCT+"identifier") if json.loads(x) in sources]
            if len(set(ids))!=1:raise ValueError("Ambiguous source identity")
            refs=objects(p,a,V+"evidence")
            if not refs:raise ValueError("No evidence")
            for ev in refs:
                ev=ev[1:-1]
                if one(p,ev,PROV+"wasDerivedFrom",True)!=doc:raise ValueError("Evidence points to wrong document")
                loc=one(p,ev,V+"location");quote=one(p,ev,RDF+"value")
                if not quote.strip() or quote not in sources[ids[0]]["passages"].get(loc,""):raise ValueError("Source passage mismatch")
                evidence+=1
    if not used or used!=graphs.keys():raise ValueError("Orphan or missing graph")
    return {"graphs":len(used),"verified_evidence":evidence}
