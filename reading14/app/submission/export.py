"""Convert evidence-checked claim records to RDF 1.1 N-Quads, offline."""
import json
import sys
import uuid
from pathlib import Path

NP="http://www.nanopub.org/nschema#"
RDF="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
PROV="http://www.w3.org/ns/prov#"
DCT="http://purl.org/dc/terms/"
V="urn:paper-claims:v1:"
REL={"measures","compares","associatedWith","predicts","proposes","reports","causes"}

def iri(value):
    return "<"+value+">"

def literal(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("Expected nonempty string")
    return json.dumps(value,ensure_ascii=False)

def export(data):
    lines=[]
    seen=set()
    def add(s,p,o,g):
        lines.append(f"{iri(s)} {iri(p)} {o} {iri(g)} .")
    for c in data["claims"]:
        source=data["sources"][c["source"]]
        relation=c["relation"]
        if relation not in REL: raise ValueError("Unknown relation: "+relation)
        if c["basis"] not in {"direct","inference"}: raise ValueError("Unknown basis")
        base="urn:uuid:"+str(uuid.uuid5(uuid.NAMESPACE_URL,json.dumps([data["case_id"],c["source"],source.get("version"),c["id"]],ensure_ascii=False)))
        if base in seen: raise ValueError("Duplicate claim id within source")
        seen.add(base)
        head,a,p,i=[base+"#"+s for s in ("Head","Assertion","Provenance","PublicationInfo")]
        add(base,RDF+"type",iri(NP+"Nanopublication"),head)
        for pred,node in [("hasAssertion",a),("hasProvenance",p),("hasPublicationInfo",i)]:
            add(base,NP+pred,iri(node),head)
        claim=base+"#claim"
        for field in ("subject","object","statement","scope"):
            add(claim,V+field,literal(c[field]),a)
        add(claim,V+"relation",iri(V+relation),a)
        doc=base+"#source"
        add(a,PROV+"wasDerivedFrom",iri(doc),p)
        add(doc,DCT+"identifier",literal(c["source"]),p)
        for field,pred in [("title","title"),("version","hasVersion"),("year","issued"),("doi","identifier")]:
            if source.get(field): add(doc,DCT+pred,literal(str(source[field])),p)
        for author in source.get("authors",[]): add(doc,DCT+"creator",literal(author),p)
        if not c["evidence"]: raise ValueError("Missing evidence")
        for index,e in enumerate(c["evidence"],1):
            location=e["location"]
            quote=e["quote"]
            if quote not in source["passages"][location]: raise ValueError(f"Wrong quote at {location}")
            ev=base+"#e"+str(index)
            add(a,V+"evidence",iri(ev),p)
            add(ev,PROV+"wasDerivedFrom",iri(doc),p)
            add(ev,V+"location",literal(location),p)
            add(ev,RDF+"value",literal(quote),p)
        for field in ("basis","reason"): add(a,V+field,literal(c[field]),p)
        add(base,DCT+"creator",literal(data["creator"]),i)
        add(base,V+"case",literal(data["case_id"]),i)
        add(base,V+"recordId",literal(c["id"]),i)
    return "\n".join(lines)+("\n" if lines else "")

if __name__=="__main__":
    data=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    from validate import validate
    text=export(data)
    validate(text,data["sources"])
    Path(sys.argv[2]).write_text(text,encoding="utf-8")
