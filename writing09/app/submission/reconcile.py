"""Resolve selected parameters against frozen JSON sources; Python 3.8+."""
import json
import math
import sys
import re
from pathlib import Path

def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key}")
        result[key] = value
    return result

def reject_constant(token):
    raise ValueError(f"Non-finite JSON number: {token}")

def resolve(root, ref):
    path=(root/ref["file"]).resolve()
    if root.resolve() not in path.parents: raise ValueError("Source outside input root")
    node=json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields, parse_constant=reject_constant)
    pointer=ref["pointer"]
    if not isinstance(pointer,str) or (pointer and not pointer.startswith("/")):
        raise ValueError("Expected a JSON pointer")
    parts = pointer[1:].split("/") if pointer else []
    for part in parts:
        if re.search(r"~(?![01])",part): raise ValueError("Invalid JSON pointer escape")
        key=part.replace("~1","/").replace("~0","~")
        if isinstance(node,list):
            if not re.fullmatch(r"0|[1-9][0-9]*",key): raise ValueError("Invalid array index")
            node=node[int(key)]
        else: node=node[key]
    if node is None or isinstance(node,(list,dict)): raise ValueError("Expected scalar evidence")
    if isinstance(node, float) and not math.isfinite(node):
        raise ValueError("Numeric evidence exceeds finite float range")
    return node

def comparable(v):
    if type(v) in (float,int):return ("number",v)
    return (type(v).__name__,v)

def reconcile(root, rows):
    out=[]
    seen=set()
    for r in rows:
        key=tuple(r[f] for f in ("run","phase","object","name"))
        if key in seen or not all(key): raise ValueError(f"Invalid parameter key {key}")
        seen.add(key)
        entries=[]
        unresolved=[]
        for ref in r["sources"]:
            if ref["kind"] not in ("effective","configured","default"): raise ValueError("Unknown evidence kind")
            try:
                entries.append(dict(ref,value=resolve(root,ref)))
            except (OSError,KeyError,IndexError,ValueError,TypeError) as exc:
                unresolved.append(dict(ref,error=f"{type(exc).__name__}: {exc}"))
        row={k:r[k] for k in ("run","phase","object","name","unit")}
        row.update(status="missing",value=None,evidence=entries,unresolved=unresolved)
        for kind in ("effective","configured","default"):
            candidates=[e["value"] for e in entries if e["kind"]==kind]
            if candidates:
                agrees=len({comparable(v) for v in candidates})==1
                row.update(status=kind if agrees else "conflict",value=candidates[0] if agrees else None)
                break
        if unresolved:
            row.update(status="partial",value=None)
        row["disagreement"]=len({comparable(e["value"]) for e in entries})>1
        out.append(row)
    return out

if __name__=="__main__":
    root,plan,output=map(Path,sys.argv[1:])
    rows=json.loads(plan.read_text(encoding="utf-8-sig"))
    facts=reconcile(root,rows)
    output.write_text(json.dumps(facts,ensure_ascii=False,indent=2),encoding="utf-8")
