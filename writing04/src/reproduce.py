from pathlib import Path
import sys,json
from copy import deepcopy
root=Path(__file__).resolve().parents[1]/"app/submission"
sys.path.insert(0,str(root))
from citations import compile_doc
p=json.loads((root/"example.json").read_text(encoding="utf-8-sig"))
body="First {{cite:x}}. Second {{cite:y}}."
r=compile_doc(body,p)
assert r["body"]=="First [1]. Second [1, 2]."
assert [i["record"]["id"] for i in r["references"]]==["A","B"]
q=deepcopy(p)
q["clusters"]["y"]["refs"]=["B","A"]
assert compile_doc("Caption {{cite:y}}. Body {{cite:x}}.",q)["body"]=="Caption [1, 2]. Body [2]."
del q["clusters"]["y"]
assert compile_doc("Body {{cite:x}}.",q)["uncited"]==["B"]
for fault in ("unknown","duplicate","missing"):
    q=deepcopy(p)
    txt=body
    if fault=="unknown": q["clusters"]["x"]["refs"]=["absent"]
    elif fault=="duplicate": txt+=" {{cite:x}}"
    else: txt=txt.replace("{{cite:x}}","")
    try: compile_doc(txt,q)
    except ValueError: pass
    else: raise AssertionError(fault)
print("PASS: grouped numbering, deduplicated bibliography, reordered caption, deleted occurrence, unknown key, duplicate marker and missing marker.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from styles import format_article
record=dict(authors=[dict(family="Lin",given="Mei")],year="2020",title="Fixture",journal="Example",volume="3",issue="2",pages="1–4")
for style,expected in [("APA7","Lin, M. (2020). Fixture. Example, 3(2), 1–4."),("GB/T7714-2015","LIN M. Fixture[J]. Example, 2020, 3(2): 1–4.")]:
    compare(style+" article rendered exactly",int(record["title"]==expected),int(format_article(record,style)==expected),1)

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

pair=dict(record,authors=[dict(family="Lin",given="Mei"),dict(family="Doe",given="John")])
assert format_article(pair,"APA7").startswith("Lin, M., & Doe, J.")

plan={"style":"APA7","references":[dict(record,id="a")],"clusters":{"s":{"locator":"intro","refs":["a"]}}}
result=compile_doc("Test {{cite:s}}.",plan)
assert result["body"]=="Test (Lin, 2020)." and len(result["references"])==1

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

from styles import format_article
record = dict(authors=[dict(family="Lee",given="Min-Jae Hye")],year="2025",title="Example",journal="J",volume="1",pages="1–2")
assert format_article(record,"APA7").startswith("Lee, M.-J. H. (2025)")
