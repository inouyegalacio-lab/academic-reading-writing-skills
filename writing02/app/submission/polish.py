"""Apply reviewed edits to an immutable UTF-8 manuscript and report drift."""
import argparse
import difflib
import json
import re
from pathlib import Path

PATTERNS = {
    "quantities": r"[+−-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?(?:[ \t]*(?:%|‰|°C|MPa|mPa|Pa|mV|µM|μM|mM|mg|kg|nm|mm|ms|Hz|kPa|MPa|mL|mol))?",
    "comparisons": r"<=|>=|!=|≤|≥|≠|<|>|≈",
    "references": r"\\(?:cite\w*|ref|eqref|autoref)\s*(?:\[[^\]]*\]\s*)*\{[^{}]*\}|\[\d+(?:\s*[,–-]\s*\d+)*\]|(?:Fig(?:ure)?\.?|Table|Eq\.?|图|表)\s*\d+[a-zA-Z]?",
    "qualifiers": r"\b(?:may|might|suggests?|only|not|unlikely|associated|causes?|approximately|significantly)\b|可能|仅|未|不显著|显著|相关|导致|约",
}
def apply(source, edits):
    end=0
    parts=[]
    log=[]
    findings=[]
    for e in edits:
        a,b=e["start"],e["end"]
        if not (end<=a<b<=len(source)) or source[a:b]!=e["before"]:
            raise ValueError("Overlapping edits or stale span at "+str(a))
        before,after=e["before"],e["after"]
        if not after.strip() or not e["type"].strip() or not e["reason"].strip():
            raise ValueError("Missing replacement, edit type or rationale")
        for name,pattern in PATTERNS.items():
            tokens=lambda s:[(m.group().casefold() if name=="qualifiers" else m.group()) for m in re.finditer(pattern,s,re.I)]
            if tokens(before)!=tokens(after):
                findings.append(dict(start=a,check=name,before=tokens(before),after=tokens(after)))
        for token in e.get("protect",[]):
            if token not in before or before.count(token)!=after.count(token):
                findings.append(dict(start=a,check="protected",token=token))
        parts.extend([source[end:a],after])
        end=b
        log.append(dict(e,changes=[(before[i:j],after[k:l]) for op,i,j,k,l in difflib.SequenceMatcher(None,before,after,autojunk=False).get_opcodes() if op!="equal"]))
    return "".join(parts)+source[end:],log,findings

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("source","edits","out"): p.add_argument(arg,type=Path)
    args=p.parse_args()
    text=args.source.read_bytes().decode("utf-8-sig")
    polished,log,flags=apply(text,json.loads(args.edits.read_text(encoding="utf-8-sig")))
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"polished.txt").write_bytes(polished.encode("utf-8"))
    (args.out/"audit.json").write_text(json.dumps({"changes":log,"review":flags},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{len(log)} edits; {len(flags)} review flags")
