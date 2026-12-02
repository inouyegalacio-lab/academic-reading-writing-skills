"""Conservative bilingual sentence inventory; never guess unmatched alignments."""
import re
from collections import defaultdict

def sentences(text):
    start=0
    for m in re.finditer(r'[。！？!?]+[”’"]?|\.(?=\s+[A-Z]|$)',text):
        if re.search(r"\b(?:Fig|Dr|Eq|et al|e\.g|i\.e)\.$",text[:m.end()]):continue
        if text[start:m.end()].strip():yield start+len(text[start:m.end()])-len(text[start:m.end()].lstrip()),m.end(),text[start:m.end()].strip()
        start=m.end()
    if text[start:].strip():yield start+len(text[start:])-len(text[start:].lstrip()),len(text.rstrip()),text[start:].strip()

def align(paragraphs):
    result=[]
    for p in paragraphs:
        src=list(sentences(p["source"]));dst=list(sentences(p["target"]))
        for i,(a,b,t) in enumerate(src):
            result.append(dict(id=f'{p["paragraph"]}.s{i+1}',page=p["page"],paragraph=p["paragraph"],span=[a,b],quote=p["source"][a:b],text=t,translation=dst[i][2] if len(dst)==len(src) else None,status="candidate" if len(dst)==len(src) else "review",target_paragraph=p["target"]))
    return result

def glossary(rows,preferred):
    out=defaultdict(list)
    for r in rows:
        for term in preferred:
            pat=r"(?<![A-Za-z0-9])"+re.escape(term)+r"(?![A-Za-z0-9])"
            if re.search(pat,r["text"],re.I):out[term].append(r["id"])
    return [dict(source=t,target=preferred[t],ids=ids,first=ids[0]) for t,ids in out.items()]
