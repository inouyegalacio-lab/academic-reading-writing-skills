"""Conservative mention alignment and explicit verb-based edge candidates."""
import re
import unicodedata
def norm(s):return " ".join(unicodedata.normalize("NFC",s).casefold().split())

def align(a,b):
    names=lambda n:{norm(x) for x in [n["label"]]+n.get("aliases",[])}
    if not names(a)&names(b):return "unresolved"
    if a["type"]!=b["type"]:return "distinct"
    if a["type"] in {"sample","model_run","dataset_instance"}:
        def sources(node):
            ids = {e["source_id"] for e in node.get("evidence", [])}
            if node.get("source_id"):
                ids.add(node["source_id"])
            return ids
        left, right = sources(a), sources(b)
        if not left or not right:
            return "unresolved"
        if left.isdisjoint(right):
            return "distinct"
    if a.get("identifier") and b.get("identifier"):return "shared_concept" if a["identifier"]==b["identifier"] else "distinct"
    if a.get("definition") and norm(a["definition"])==norm(b.get("definition","")):return "shared_concept"
    return "unresolved"

def extract_edges(source,para,text,entities):
    # Exact named arguments only. Avoid dependence on a general syntactic parser.
    def belongs_to_source(entity):
        if entity.get("source_id") and entity["source_id"] != source:
            return False
        mentions = entity.get("evidence", [])
        return not mentions or any(item.get("source_id") == source for item in mentions)
    entities = [entity for entity in entities if belongs_to_source(entity)]
    found=[]
    for a in entities:
        for b in entities:
            if a["id"]==b["id"]:continue
            pat=r"(?<!\w)"+re.escape(a["label"])+r"\s+(uses|measures|used|measured)\s+"+re.escape(b["label"])+r"(?!\w)"
            for m in re.finditer(pat,text,re.I):
                found.append(dict(subject=a["id"],object=b["id"],relation="uses" if m[1].lower().startswith("us") else "measures",status="candidate",evidence=[dict(source_id=source,paragraph_id=para,quote=m[0])]))
    return found
