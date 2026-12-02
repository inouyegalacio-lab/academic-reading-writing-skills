"""Render reviewed citation clusters in manuscript traversal order (stdlib)."""
import argparse
import json
import re
from pathlib import Path

MARK=re.compile(r"\{\{cite:([A-Za-z0-9_.-]+)\}\}")

def compile_doc(text, plan):
    records={}
    for r in plan["references"]:
        if not r.get("formatted"):
            from styles import format_article
            r=dict(r,formatted=format_article(r,plan["style"]))
        key=r["id"]
        if key in records or not r["formatted"].strip(): raise ValueError(f"Invalid reference {key}")
        records[key]=r
    redirects={}
    for m in plan.get("merges",[]):
        a,b=m["from"],m["to"]
        if a==b or a in redirects or a not in records or b not in records or not m["reason"].strip():
            raise ValueError(f"Invalid merge: {a} to {b}")
        redirects[a]=b
    if set(redirects)&set(redirects.values()): raise ValueError("Flatten reviewed merges to canonical records")
    nums={}
    log=[]
    used=set()
    def replace(match):
        cid=match[1]
        if cid in used: raise ValueError(f"Duplicate occurrence ID {cid}")
        used.add(cid)
        c=plan["clusters"][cid]
        if not c["locator"].strip() or not c["refs"]: raise ValueError(f"Incomplete cluster {cid}")
        numbers=[]
        for key in c["refs"]:
            if key not in records: raise ValueError(f"Unknown reference {key}")
            k=redirects.get(key,key)
            n=nums.setdefault(k,len(nums)+1)
            if n not in numbers: numbers.append(n)
        mark="["+ ", ".join(str(n) for n in sorted(numbers))+"]"
        if plan.get("style")=="APA7":
            from styles import author_year
            group=[k for k in nums if nums[k] in numbers]
            labels=sorted(author_year(records[k]) for k in group)
            # A reviewed year_suffix resolves indistinguishable author-year labels.
            mark="("+"; ".join(labels)+")"
        log.append(dict(cluster=cid,locator=c["locator"],original_ids=c["refs"],mark=mark))
        return mark
    rendered=MARK.sub(replace,text)
    if "{{cite:" in rendered or used!=set(plan["clusters"]): raise ValueError("Malformed or missing marker")
    bibliography=[dict(number=n,record=records[k]) for k,n in nums.items()]
    if plan.get("style")=="APA7":
        from styles import author_year
        labels=[author_year(records[k]) for k in nums]
        if len(labels)!=len(set(labels)):raise ValueError("Ambiguous author-year labels; review authors and year_suffix")
        bibliography=[dict(record=records[k]) for k in sorted(nums,key=lambda k:author_year(records[k]).casefold())]
    return {"body":rendered,"references":bibliography,"mapping":log,
            "uncited":[k for k in records if k not in nums and k not in redirects],"merges":plan.get("merges",[])}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("draft","plan","output"): p.add_argument(arg,type=Path)
    args=p.parse_args()
    data=compile_doc(args.draft.read_text(encoding="utf-8-sig"),json.loads(args.plan.read_text(encoding="utf-8-sig")))
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
