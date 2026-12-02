from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from anchors import index, verify
blocks=index("Method\n\nOnly coated samples were measured.\fResults\n\nMedian loss was 2 mg.")
assert len(blocks)==4 and blocks["p2.b2"]=="Median loss was 2 mg."
def note(anchor,quote):
    return {"id":"N1","claim":"Median loss was 2 mg.","evidence":[{"anchor":anchor,"quote":quote}]}
ok=note("p2.b2","Median loss was 2 mg.")
assert not verify(blocks,[ok])
assert verify(blocks,[note("p1.b2","Median loss was 2 mg.")])[0][1]=="quote mismatch"
assert verify(blocks,[note("p2.b2","Median loss was 3 mg.")])[0][1]=="quote mismatch"
assert verify(blocks,[note("p3.b2","Median loss was 2 mg.")])[0][1]=="unknown anchor"
assert verify(blocks,[ok,ok])[0][1]=="duplicate note ID"
print("PASS: page indexing, valid note, misplaced quote, altered quantity, unknown anchor and duplicate ID.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from relocate import ordered_blocks,relocate
rows=[([x,y,x+30,y+8],t) for y,a,b in [(20,"A","C"),(40,"B","D")] for x,t in [(10,a),(150,b)]]
blocks=ordered_blocks([dict(width=250,rows=[]),dict(width=250,rows=rows)])
expected=list("ABCD")
compare("correct positions in row-first or column-first order",sum(r[1]==t for r,t in zip(rows,expected)),sum(a==b for a,b in zip(blocks.values(),expected)),4)
compare("source quote recovered after cover inserted",int(blocks.get("p1.b2")=="B"),int(relocate("p1.b2","B",blocks)["new"]=="p2.b2"),1)
assert relocate("p1.b2","B",dict(blocks,extra="B"))["status"]=="ambiguous"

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

# Identical text repeating on the old page must not silently win.
assert relocate("p1.b1","same",{"p1.b1":"same","p2.b1":"same"})["new"] is None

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

for value in ("12 mg", "0.2 mg", "−2 mg", "2 mgX"):
    changed = {"p2.b1": "测得" + value + "。"}
    assert relocate("p1.b1", "2 mg", changed)["status"] == "missing"
    assert verify(changed, [note("p2.b1","2 mg")])
moved = {"p2.b1":"测得2 mg。","p3.b1":"测得12 mg。"}
assert relocate("p1.b1","2 mg",moved)["new"] == "p2.b1"
assert not verify(moved, [note("p2.b1","2 mg")])
print("PASS changed numeric evidence rejected in both verification and relocation")

assert any("note ID" in issue[1] for issue in verify({"p1.b1":"A"},[dict(note("p1.b1","A"),id=" ")]))

for invalid in ([], None):
    assert verify({"p1.b1":"A"},[dict(note("p1.b1","A"),id=invalid)])[0][1]=="empty or invalid note ID"
