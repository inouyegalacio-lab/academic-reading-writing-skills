"""Conservative bilingual sentence inventory; never guess unmatched alignments."""
import re
from collections import Counter
from collections import defaultdict

def sentences(text):
    start=0
    for m in re.finditer(r'[。！？!?]+[”’"]?|[.][”’"]?(?=\s+[A-Z]|$)',text):
        if re.search(r"\b(?:Fig|Dr|Eq|et al|e\.g|i\.e)\.$",text[:m.end()]):continue
        if text[start:m.end()].strip():yield start+len(text[start:m.end()])-len(text[start:m.end()].lstrip()),m.end(),text[start:m.end()].strip()
        start=m.end()
    if text[start:].strip():yield start+len(text[start:])-len(text[start:].lstrip()),len(text.rstrip()),text[start:].strip()

def align(paragraphs):
    paragraphs = list(paragraphs)
    counts = Counter(p["paragraph"] for p in paragraphs)
    result = []
    seen = set()
    for p in paragraphs:
        key = (p["page"], p["paragraph"])
        if key in seen:
            raise ValueError(f"Duplicate page/paragraph locator: {key}")
        seen.add(key)
        src = list(sentences(p["source"]))
        dst = list(sentences(p["target"]))
        prefix = p["paragraph"]
        if counts[prefix] > 1:
            prefix = f"p{p['page']}.{prefix}"
        for i, (a, b, text) in enumerate(src):
            match = dst[i] if len(dst) == len(src) else None
            result.append(dict(id=f"{prefix}.s{i+1}", page=p["page"],
                               paragraph=p["paragraph"], span=[a,b], quote=p["source"][a:b],
                               text=text, translation=match[2] if match else None,
                               target_span=list(match[:2]) if match else None,
                               status="candidate" if match else "review", target_paragraph=p["target"]))
    if len({r["id"] for r in result}) != len(result):
        raise ValueError("Ambiguous generated sentence IDs; use unique paragraph labels")
    return result

def glossary(rows,preferred):
    out=defaultdict(list)
    for r in rows:
        for term in preferred:
            pat=r"(?<![A-Za-z0-9])"+re.escape(term)+r"(?![A-Za-z0-9])"
            if re.search(pat,r["text"],re.I):out[term].append(r["id"])
    return [dict(source=t,target=preferred[t],ids=ids,first=ids[0]) for t,ids in out.items()]
