from pathlib import Path
import json,sys,tempfile,shutil
root=Path(__file__).resolve().parents[1]/"app/submission"
sys.path.insert(0,str(root))
from texbuild import build,diagnose
import os
os.environ["SKILL_TEX_OFFLINE"]="1"
engines=[e for e in ("tectonic","xelatex","pdflatex","lualatex") if shutil.which(e)]
note=None
with tempfile.TemporaryDirectory() as temp:
    d=Path(temp)
    shutil.copy(root/"example.tex",d)
    for n,engine in enumerate(engines):
        out=d/f"build-{n}"
        if build(d/"example.tex",out,engine,180)=="compiled":
            aux=(out/"example.aux").read_text()
            assert all(r"\newlabel{"+label+"}{{1}" in aux for label in ("tab:readings","eq:mean"))
            text=(d/"example.tex").read_text()
            (d/"broken.tex").write_text(text.replace(r"\ref{tab:readings}",r"\ref{tab:missing}"))
            assert build(d/"broken.tex",d/f"unresolved-{n}",engine,180)=="unresolved"
            (d/"syntax.tex").write_text(text.replace(r"\maketitle",r"\undefinedfixturecommand"))
            assert build(d/"syntax.tex",d/f"error-{n}",engine,180)=="failed"
            try: build(d/"example.tex",out,engine,180)
            except ValueError: pass
            else: raise AssertionError("Reused stale build directory")
            note=f"real {engine} build"
            break
    if note is None:
        # No usable TeX engine in this image (missing binary, or no cached TeX
        # resources in a network-isolated sandbox). Verify the documented
        # fallback instead of pretending a PDF was produced: the exact failed
        # command, the console and build.json must be recorded and the caller
        # must still be able to publish partial status.
        assert build(d/"example.tex",d/"nobuild","tectonic",60) in ("failed","not_compiled")
        report=json.loads((d/"nobuild/build.json").read_text())
        assert report["status"] in ("failed","not_compiled") and report["error"] and report["pdf"] is None
        assert report["command"][0]=="tectonic" and (d/"nobuild/console.txt").is_file()
        try: build(d/"example.tex",d/"nobuild","tectonic",60)
        except ValueError: pass
        else: raise AssertionError("Reused stale build directory")
        note="DEGRADED not compiled; real PDF tests skipped: "+report["error"][:200]
    assert diagnose(r"Overfull \hbox (2pt too wide)")["layout"]
    assert diagnose("! LaTeX Error: File `missing.sty' not found.")["fatal"]
print(f"Build verification: {note}; PASS stale directory rejection and static diagnostic rules.")

import json
def compare(target,baseline,actual,reference):
    assert actual==reference, (target,actual,reference)
    print("COMPARE",json.dumps(dict(target=target,baseline=baseline,actual=actual,reference=reference),ensure_ascii=True))
from static_check import inspect_tex
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/"m.tex";f.write_text(r"\ref{lost}\label{x}\label{x}")
    stats=inspect_tex(f)
    compare("undefined label before compilation",len(diagnose("")["unresolved"]),len(stats["undefined"]),1)
    compare("duplicate label before compilation",len(diagnose("")["unresolved"]),len(stats["duplicates"]),1)

from unittest.mock import patch
with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)/"cli"
    cmd=[sys.executable,"-B","-S",str(root/"texbuild.py"),str(root/"example.tex"),str(out),"--engine","tectonic"]
    import subprocess
    proc=subprocess.run(cmd,env=dict(os.environ,PATH=""),capture_output=True)
    rr=json.loads((out/"build.json").read_text())
    assert proc.returncode==0 and rr["status"]=="not_compiled" and rr["compiled"] is False
    assert rr["command"][0]=="tectonic" and "missing from PATH" in rr["error"] and rr["static"]["files"]==1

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

from static_check import inspect_tex
with tempfile.TemporaryDirectory() as td:
    doc = Path(td)/"main.tex"
    doc.write_text(r"row\\% \ref{commented}"+"\n"+r"10\% \ref{visible}",encoding="utf-8")
    assert inspect_tex(doc)["undefined"] == ["visible"]
