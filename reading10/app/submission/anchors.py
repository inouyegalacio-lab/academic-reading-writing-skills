"""Index page-separated UTF-8 text and verify claim-to-passage links."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

def norm(s):
    return " ".join(unicodedata.normalize("NFC", s).split())

def index(text):
    blocks = {}
    for p,page in enumerate(text.split("\f"),1):
        paragraphs = [norm(t) for t in re.split(r"\n[ \t]*\n",page) if norm(t)]
        for i,t in enumerate(paragraphs,1):
            blocks[f"p{p}.b{i}"] = t
    return blocks

def verify(blocks, notes):
    seen=set()
    issues=[]
    for n in notes:
        key=n["id"]
        if key in seen: issues.append([key,"duplicate note ID"])
        seen.add(key)
        if not n.get("claim","").strip(): issues.append([key,"empty claim"])
        if not n.get("evidence"): issues.append([key,"missing evidence"])
        for e in n.get("evidence",[]):
            anchor=e["anchor"]
            quote=norm(e["quote"])
            if anchor not in blocks: issues.append([key,"unknown anchor",anchor])
            elif not quote or quote not in norm(blocks[anchor]):
                issues.append([key,"quote mismatch",anchor])
    return issues

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("text",type=Path,help="page-delimited source text")
    p.add_argument("--notes",type=Path,help="JSON array of evidence-bearing notes")
    args=p.parse_args()
    blocks=index(args.text.read_text(encoding="utf-8-sig"))
    out=blocks if args.notes is None else verify(blocks,json.loads(args.notes.read_text(encoding="utf-8-sig")))
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return int(bool(out)) if args.notes else 0

if __name__=="__main__":
    raise SystemExit(main())
