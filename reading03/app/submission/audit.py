"""Audit source inventory against translated segments. Python 3.8+, stdlib."""
import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

def normalized(text):
    return unicodedata.normalize("NFC", text).replace("−", "-").replace("μ", "µ")

number = re.compile(r"(?<![0-9.])[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?")
citation = re.compile(r"\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]")
units = re.compile(r"(?<![A-Za-zµ])(?:mV|mA|mW|MHz|GHz|nm|mm|µm|µg|mg|mL|mol|kPa|MPa|K|°C|%)(?![A-Za-z])")

quantity = re.compile(f"({number.pattern})" + r"\s*" + f"({units.pattern})")

def quantities(text):
    return Counter(quantity.findall(text))

def audit(data):
    issues = []
    def flag(kind, key, detail):
        issues.append(dict(kind=kind,id=key,detail=detail))
    src, dst = data["source"], data["translation"]
    for name,rows in (("source",src),("translation",dst)):
        for key,count in Counter(r["id"] for r in rows).items():
            if count>1: flag("duplicate",key,name)
    if [r["id"] for r in src] != [r["id"] for r in dst]:
        flag("alignment","document","Inspect missing, extra or reordered IDs")
    targets={r["id"]:r["text"] for r in dst}
    for row in src:
        key=row["id"]
        a=normalized(row["text"])
        b=normalized(targets.get(key,""))
        if not row.get("locator"): flag("locator",key,"Missing source position")
        if not b.strip(): flag("missing",key,"Empty translation")
        for kind,pattern in (("numbers",number),("citations",citation),("units",units)):
            tokens=lambda s: Counter(re.sub(r"\s+","",v) for v in pattern.findall(s))
            if tokens(a)!=tokens(b): flag(kind,key,[dict(tokens(a)),dict(tokens(b))])
        original_pairs, translated_pairs = quantities(a), quantities(b)
        if original_pairs != translated_pairs:
            def describe(pairs):
                return [{"value": value, "unit": unit, "count": count}
                        for (value, unit), count in sorted(pairs.items())]
            flag("quantities", key, [describe(original_pairs), describe(translated_pairs)])
        for literal in row.get("protect",[]):
            if a.count(normalized(literal)) != b.count(normalized(literal)):
                flag("protected",key,literal)
        for term in data.get("terms",[]):
            if term.get("ids") and key not in term["ids"]: continue
            if normalized(term["source"]).casefold() in a.casefold() and normalized(term["target"]) not in b:
                flag("term",key,term)
    return issues

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("ledger",type=Path)
    args=p.parse_args()
    findings=audit(json.loads(args.ledger.read_text(encoding="utf-8-sig")))
    print(json.dumps(findings,ensure_ascii=False,indent=2))
    raise SystemExit(bool(findings))
