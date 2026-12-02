import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from audit import audit
from copy import deepcopy
base={"source":[{"id":"a","text":"The offset was 3 mV [2].","locator":"illustrative paragraph 1","protect":["[2]"]}],"translation":[{"id":"a","text":"偏移量为 3 mV [2]。"}],"terms":[{"source":"offset","target":"偏移量"}]}
assert audit(base)==[]
for text,expected in [("偏移量为 4 mV [2]。","numbers"),("偏移量为 3 mA [2]。","units"),("偏移量为 3 mV [3]。","citations"),("数值为 3 mV [2]。","term")]:
    d=deepcopy(base)
    d["translation"][0]["text"]=text
    assert expected in {x["kind"] for x in audit(d)}
d=deepcopy(base)
d["translation"]=[]
assert {"missing","alignment"} <= {x["kind"] for x in audit(d)}
print("PASS: clean bilingual pair and five intentional error cases.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from sentences import align,glossary
p=dict(page=2,paragraph="P2",source="Offset was 3 mV. Offset fell.",target="偏移为3 mV。偏移降低。")
rs=align([p])
compare("paragraph locator versus sentence IDs",len({p["paragraph"]}),len({r["id"] for r in rs}),2)
p["target"]="偏移降低。"
compare("source sentences retained on count mismatch",len(list(zip(rs,[p["target"]]))),len(align([p])),2)
assert all(r["status"]=="review" for r in align([p]))
assert glossary(rs,{"offset":"偏移"})[0]["ids"]==["P2.s1","P2.s2"]

sample=dict(p,target="偏移为3 mV。偏移降低。")
assert all(sample["source"][r["span"][0]:r["span"][1]]==r["text"] for r in align([sample]))

# Optional local replay archive; never overwrites an existing file or performs I/O to a service.
if "--replay-zip" in sys.argv:
    import zipfile
    from pathlib import Path
    dest=Path(sys.argv[sys.argv.index("--replay-zip")+1])
    base=Path(__file__).resolve().parents[1]
    skill_dir=base/"app/submission"
    files=[base/name for name in ("README.md","characterization.json","GITHUB_URL.txt","src/reproduce.py")]
    for path in skill_dir.rglob("*"):
        if any(part in {".qa","__pycache__"} for part in path.parts):continue
        if path.is_symlink():raise ValueError(f"Symlink: {path}")
        if path.is_file():files.append(path)
    payload={}
    for path in files:
        if path.is_symlink():raise ValueError(f"Symlink: {path}")
        data=path.read_bytes()
        data.decode("utf-8")
        if len(data)>500000:raise ValueError(f"Oversize: {path}")
        payload[path.relative_to(base).as_posix()]=data
    if len(payload)>50 or sum(map(len,payload.values()))>2000000:raise ValueError("Archive exceeds replay budget")
    with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(payload.items()):archive.writestr(name,data)

from contract_check import check as check_delivery
from tempfile import TemporaryDirectory
with TemporaryDirectory() as output_dir:
    output_dir = Path(output_dir)
    case = {"case_id":"local"}
    report = {"case_id":"local","status":"typo","sources":[],"uncertainty":[],
              "changes":[],"artifacts":[],"result":{}}
    assert any("$.status" in issue for issue in check_delivery(report, case, output_dir))
    report["status"] = "success"
    assert not check_delivery(report, case, output_dir)
    report["artifacts"] = ["missing.txt"]
    assert check_delivery(report, case, output_dir)
    custom = dict(case, output_contract={"required":["answer"],"properties":{"answer":{"type":"integer"}}})
    assert not check_delivery({"case_id":"local","answer":2}, custom, output_dir)
    assert check_delivery({"case_id":"local","answer":True}, custom, output_dir)
print("PASS invalid status, missing artifact, and case-specific output contract")

def quantity_issues(target):
    data = {"source":[{"id":"q","locator":"p2","text":"3 mV and 5 mg"}],
            "translation":[{"id":"q","text":target}]}
    return [item["kind"] for item in audit(data)]
assert quantity_issues("5 mV 和 3 mg") == ["quantities"]
assert not quantity_issues("5 mg 和 3 mV")
print("PASS swapped value/unit pairs flagged; reordered intact pairs accepted")

paired = align([sample,dict(sample,page=3)])
assert len({r["id"] for r in paired}) == len(paired)
for r in paired:
    start,end = r["target_span"]
    assert r["target_paragraph"][start:end] == r["translation"]
assert all(r["target_span"] is None for r in align([p]))
print("PASS bilingual character ranges and page-scoped paragraph IDs")

from sentences import sentences
quoted = 'She wrote “Signal fell.” It recovered.'
parts = list(sentences(quoted))
assert [row[2] for row in parts] == ['She wrote “Signal fell.”','It recovered.']
assert all(quoted[a:b] == t for a,b,t in parts)
