
from pathlib import Path
import sys,json
from copy import deepcopy
root=Path(__file__).resolve().parents[1]/"app/submission"
sys.path.insert(0,str(root))
from export import export
from validate import validate
d=json.loads((root/"example.json").read_text(encoding="utf-8-sig"));s=export(d)
assert validate(s,d["sources"])==dict(graphs=4,verified_evidence=1)
assert export(d)==s
import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
for name,bad in [("dangling graph",s.replace("#Assertion> .","#Lost> .")),("false quote",s.replace(next(iter(d["claims"]))["evidence"][0]["quote"],"UNSUPPORTED"))]:
    syntax_pass=all(line.endswith(" .") for line in bad.splitlines())
    try:validate(bad,d["sources"])
    except ValueError:detected=1
    else:detected=0
    compare(name+" detection versus line terminator check",int(not syntax_pass),detected,1)
for change in ("quote","location","relation","duplicate"):
    m=deepcopy(d); c=m["claims"][0]
    if change=="duplicate":m["claims"].append(c)
    elif change=="relation":c["relation"]="invalid"
    else:c["evidence"][0][change]="wrong"
    try:export(m)
    except (KeyError,ValueError):pass
    else:raise AssertionError(change)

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

m=deepcopy(d);m["claims"].append(dict(m["claims"][0],id="C2"))
assert validate(export(m),m["sources"])["graphs"]==8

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

from export import V
for predicate in ("subject","object","relation"):
    broken = "\n".join(line for line in s.splitlines() if "<"+V+predicate+">" not in line)
    try:
        validate(broken,d["sources"])
    except ValueError:
        pass
    else:
        raise AssertionError("Missing assertion field accepted: "+predicate)
