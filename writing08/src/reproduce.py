import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from audit import audit
from example import fixture
draft,data=fixture()
assert audit(draft,data)==[]
for field,expected in [("quote","quote or locator mismatch"),("cite","citation missing from mapped draft span"),("scope","missing scope or gap derivation"),("kind","own-work evidence missing"),("span","draft span absent or ambiguous")]:
    draft,data=fixture()
    if field in ("quote","cite"): data["claims"][0]["evidence"][0][field]="unknown"
    elif field=="scope": data["claims"][2]["scope"]=""
    elif field=="kind": data["sources"]["M"]["kind"]="prior"
    else: data["claims"][0]["span"]="absent"
    assert expected in {x["issue"] for x in audit(draft,data)}
print("PASS: complete fixture, misquote, wrong citation marker, unbounded gap, wrong contribution source and missing draft span.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from coverage_map import uncovered
draft,data=fixture()
for label,extra in [("omitted sentence"," All sensors improved."),("omitted clause","，且所有环境均适用。")]:
    altered=draft+extra
    legacy_errors=sum(c["span"] not in altered for c in data["claims"])
    compare(label+" detected",legacy_errors,len(uncovered(altered,data)),1)
assert not uncovered(draft,data)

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

from coverage_map import uncovered
draft_text = "Mapped.  \n  遗漏的主张。  \n"
gaps = uncovered(draft_text, {"claims":[{"span":"Mapped."}]})
assert len(gaps) == 1
start,end,fragment = gaps[0]
assert draft_text[start:end] == fragment == "遗漏的主张。"
