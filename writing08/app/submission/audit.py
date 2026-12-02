"""Audit an introduction's claim ledger against the final draft and frozen passages."""
import json
import sys
from pathlib import Path

ROLES={"background","related","gap","contribution"}

def audit(draft,data):
    issues=[]
    seen=set()
    roles=set()
    for c in data["claims"]:
        key=c["id"]
        def flag(msg):
            issues.append({"id":key,"issue":msg})
        if key in seen: flag("duplicate ID")
        seen.add(key)
        role=c["role"]
        roles.add(role)
        if role not in ROLES: flag("unknown role")
        if not c["span"].strip() or draft.count(c["span"])!=1: flag("draft span absent or ambiguous")
        if not c["evidence"]: flag("no evidence")
        supported=set()
        for e in c["evidence"]:
            source=data["sources"].get(e["source"])
            if not source or not e["quote"].strip() or e["quote"] not in source["passages"].get(e["locator"],""):
                flag("quote or locator mismatch")
                continue
            supported.add(source["kind"])
            if source["kind"]=="prior" and (not e.get("cite") or e["cite"] not in c["span"]):
                flag("citation missing from mapped draft span")
        if role in {"related","gap"} and "prior" not in supported: flag("prior-work evidence missing")
        if role=="contribution" and "own" not in supported: flag("own-work evidence missing")
        if role=="gap" and not all(c.get(k,"").strip() for k in ("scope","inference")):
            flag("missing scope or gap derivation")
    for role in sorted(ROLES-roles):
        issues.append({"id":None,"issue":"unmapped role: "+role})
    from coverage_map import uncovered
    for start,end,text in uncovered(draft,data):
        issues.append(dict(id=None,issue='unmapped prose',start=start,end=end,text=text))
    return issues

if __name__=="__main__":
    draft=Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    data=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))
    issues=audit(draft,data)
    print(json.dumps(issues,ensure_ascii=False,indent=2))
    raise SystemExit(bool(issues))
