import sys
from pathlib import Path
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from example import fixture
from query import run
c,g,q=fixture()
a,b,m=run(c,g,q)
assert [e["id"] for e in a["edges"]]==["Ae"]
assert [e["id"] for e in b["edges"]]==["Be"]
assert {n["id"] for n in m["nodes"]}=={"A1","B1"} and len(m["alignment"])==1
assert run(c,g,[dict(q[0],where={"relation":"causes"})])[0]["status"]=="no_supported_match"
for error in ("source","endpoint","quote"):
    broken=deepcopy(g)
    e=broken["edges"][0]
    if error=="source": e["source_id"]="B"
    elif error=="endpoint": e["object"]="unknown"
    else: e["evidence"][0]["quote"]="steel"
    try: run(c,broken,q)
    except ValueError: pass
    else: raise AssertionError(error)
print("PASS: three evidence subgraph queries, empty result, mixed source, dangling endpoint, false quote.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from rules import align,extract_edges
a=dict(id="a",label="Meter",type="sample",source_id="S1");b=dict(a,id="b",source_id="S2")
compare("different physical instances correctly separated",int(a["label"]!=b["label"]),int(align(a,b)=="distinct"),1)
objects=[a,dict(id="c",label="drift")]
text="Meter and drift are discussed."
compare("unsupported co-occurrence edges",int(all(n["label"] in text for n in objects)),len(extract_edges("S1","p1",text,objects)),0)
assert extract_edges("S1","p2","Meter measures drift.",objects)[0]["object"]=="c"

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
