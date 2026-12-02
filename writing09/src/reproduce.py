import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from reconcile import reconcile
from example import fixture
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    rows=fixture(root)
    train,test=reconcile(root,rows)
    assert train["value"]==16 and train["disagreement"] and train["status"]=="effective"
    assert test["value"]==8 and not test["disagreement"]
    row=rows[0]
    row["sources"].append(dict(row["sources"][1],pointer="/R1/train/other"))
    conflict=reconcile(root,[row])[0]
    assert conflict["value"] is None and conflict["status"]=="conflict"
    row["sources"]=row["sources"][:1]
    assert reconcile(root,[row])[0]["status"]=="configured"
    row["sources"]=[]
    assert reconcile(root,[row])[0]["status"]=="missing"
    try: reconcile(root,[row,row])
    except ValueError: pass
    else: raise AssertionError("duplicate key")
print("PASS: effective override, phase isolation, conflicting logs, config-only setting, missing setting and duplicate key.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from reconcile import comparable
compare("numeric representations classified as distinct",len({json.dumps(1),json.dumps(1.0)}),len({comparable(1),comparable(1.0)}),1)
assert comparable(True)!=comparable(1) and comparable("1")!=comparable(1)
with tempfile.TemporaryDirectory() as td:
    root=Path(td); rows=fixture(root);rows[0]["sources"][0]["pointer"]="/absent"
    try:
        from reconcile import resolve
        resolve(root,rows[0]["sources"][0]);old=1
    except KeyError:old=0
    result=reconcile(root,rows)
    compare("remaining verified phase after bad pointer",old,int(result[1]["status"]=="effective"),1)
    assert result[0]["status"]=="partial" and result[0]["unresolved"]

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

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    rows = fixture(root)
    broken = root / "ambiguous.json"
    rows[0]["sources"] = [dict(file=broken.name, pointer="/value", kind="effective")]
    for raw, reason in [
        ('{"value":4,"value":8}', "Duplicate JSON field"),
        ('{"value":NaN}', "Non-finite JSON number"),
        ('{"value":1e999}', "finite float range"),
    ]:
        broken.write_text(raw, encoding="utf-8")
        affected, unaffected = reconcile(root, rows)
        assert affected["status"] == "partial" and affected["value"] is None
        assert reason in affected["unresolved"][0]["error"]
        assert unaffected["status"] == "effective" and unaffected["value"] == 8
print("PASS ambiguous or non-finite configurations isolated from verified runs")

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

from reconcile import resolve
with tempfile.TemporaryDirectory() as td:
    work = Path(td)
    src = work/"scalar.json"
    src.write_text("16",encoding="utf-8")
    assert resolve(work,{"file":src.name,"pointer":""}) == 16
    src.write_text('{"":3}',encoding="utf-8")
    assert resolve(work,{"file":src.name,"pointer":"/"}) == 3
    try:
        resolve(work,{"file":src.name,"pointer":""})
    except ValueError: pass
    else: raise AssertionError("Container accepted as scalar")
