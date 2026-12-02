"""Find any prose fragment outside unique claim spans and reviewed exclusions."""
import re
def uncovered(draft,data):
    marked=bytearray(len(draft))
    spans=[c["span"] for c in data["claims"]]
    spans += [e["span"] for e in data.get("exclusions",[]) if e.get("reason","").strip() and e.get("kind") in {"heading","transition","bibliography"}]
    for span in spans:
        if span and draft.count(span)==1:
            a=draft.index(span);marked[a:a+len(span)]=b"x"*len(span)
    out=[]
    for m in re.finditer(b"\x00+",bytes(marked)):
        a,b=m.span();t=draft[a:b]
        if re.search(r"\w",t):
            start = a + len(t) - len(t.lstrip())
            end = b - (len(t) - len(t.rstrip()))
            out.append((start,end,draft[start:end]))
    return out
