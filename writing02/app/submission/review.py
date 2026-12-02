"""Assemble a checked, complete manuscript from a case-specific sentence inventory."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from polish import apply

MATH = re.compile(r"\$\$[\s\S]*?\$\$|(?<!\\)\$(?:\\.|[^$\n])+?\$|\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]")
def terms_in(text,term):
    left=r"(?<![A-Za-z0-9])" if term[0].isascii() and term[0].isalnum() else ""
    right=r"(?![A-Za-z0-9])" if term[-1].isascii() and term[-1].isalnum() else ""
    return list(re.finditer(left+re.escape(term)+right,text))

def grammar_candidates(sentence):
    """Narrow candidate generator; editors confirm in context."""
    found=[]
    for match in re.finditer(r"\b([Ss]amples|[Mm]easurements|[Ee]stimates) was\b",sentence):
        found.append(dict(before=match[0],after=match[1]+" were",type="agreement",reason="Plural subject takes were."))
    return found

def assemble(text,plan):
    cursor=0
    seen=set()
    pieces=[]; rows=[]; pending=[]; term_hits=[]
    for s in plan["sentences"]:
        key=s["id"]; a,b=s["start"],s["end"]
        if key in seen or not key or not s["locator"].strip():raise ValueError("Duplicate or unlocated sentence: "+key)
        seen.add(key)
        if not (cursor<=a<b<=len(text)) or text[a:b]!=s["before"]:raise ValueError("Stale or overlapping source: "+key)
        if text[cursor:a].strip():raise ValueError("Uninventoried source before "+key)
        old=s["before"]; new=s.get("after",old)
        flags=[]; changes=[]
        if new!=old:
            protected=s.get("protect",[])+MATH.findall(old)
            _,changes,flags=apply(old,[dict(start=0,end=len(old),before=old,after=new,type=s["type"],reason=s["reason"],protect=protected)])
        approvals=s.get("decisions",{})
        for f in flags:
            decision=approvals.get(f["check"],{})
            if not decision.get("reason","").strip() or not decision.get("source","").strip():
                pending.append(dict(id=key,locator=s["locator"],**f))
        held=any(f["id"]==key for f in pending)
        accepted=old if held else new
        for entry in plan.get("glossary",[]):
            if entry.get("ids") and key not in entry["ids"]:continue
            for variant in entry["variants"]:
                if variant and variant!=entry["preferred"] and terms_in(accepted,variant):
                    term_hits.append(dict(id=key,locator=s["locator"],variant=variant,preferred=entry["preferred"],sense=entry.get("sense","")))
        rows.append(dict(id=key,locator=s["locator"],start=a,end=b,before=old,proposed=new,after=accepted,
                         status="held" if held else "unchanged" if new==old else "edited",
                         type=s.get("type"),reason=s.get("reason"),diff=changes,flags=flags,decisions=approvals))
        pieces.extend([text[cursor:a],accepted]);cursor=b
    if text[cursor:].strip():raise ValueError("Uninventoried source at end")
    pieces.append(text[cursor:])
    return "".join(pieces),{"case_id":plan["case_id"],"status":"partial" if pending or term_hits else "success",
        "sources":[{"file":plan["file"],"sha256_utf8":hashlib.sha256(text.encode()).hexdigest()}],"changes":rows,
        "uncertainty":pending+term_hits,"glossary":plan.get("glossary",[]),"artifacts":["polished.txt"]}

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ("source","plan","out"):cli.add_argument(arg,type=Path)
    args=cli.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    try:
        text=args.source.read_bytes().decode("utf-8-sig")
        body,result=assemble(text,json.loads(args.plan.read_text(encoding="utf-8-sig")))
        (args.out/"polished.txt").write_bytes(body.encode("utf-8"))
    except (ValueError,KeyError,OSError,TypeError) as exc:
        result=dict(case_id=None,status="failed",sources=[{"file":str(args.source)}],changes=[],uncertainty=[str(exc)],artifacts=[])
        try:result["case_id"]=json.loads(args.plan.read_text(encoding="utf-8-sig")).get("case_id")
        except (ValueError,AttributeError,OSError):pass
    (args.out/"result.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    raise SystemExit(int(result["status"]=="failed"))
