"""Build in a new directory and classify the final TeX log."""
import os
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

patterns={
    "unresolved":r"(?:Citation|Reference) .+ undefined|undefined (?:references|citations)|multiply.defined labels",
    "rerun":r"Rerun to get cross-references right|Label\(s\) may have changed|Please \(re\)run Biber",
    "layout":r"Overfull \\[hv]box|Float too large",
    "glyph":r"Missing character:|Font shape .+ undefined",
    "fatal":r"^! |LaTeX Error:|Emergency stop|Fatal error",
}
def diagnose(log):
    return {kind:[line.strip() for line in log.splitlines() if re.search(rx,line,re.I)] for kind,rx in patterns.items()}

def build(main,out,engine,timeout):
    main=main.resolve(strict=True)
    out=out.resolve()
    if out.exists() and any(out.iterdir()): raise ValueError("Use a new or empty build directory")
    out.mkdir(parents=True,exist_ok=True)
    if engine=="tectonic":
        cmd=["tectonic","--untrusted","--keep-logs","--keep-intermediates","-o",str(out),main.name]
    else:
        flag={"pdflatex":"-pdf","xelatex":"-xelatex","lualatex":"-lualatex"}[engine]
        cmd=["latexmk","-norc",flag,"-interaction=nonstopmode","-file-line-error","-halt-on-error","-no-shell-escape","-outdir="+str(out),main.name]
    if engine=="tectonic" and os.environ.get("SKILL_TEX_OFFLINE")=="1":cmd.insert(1,"--only-cached")
    from static_check import inspect_tex
    report={"static":inspect_tex(main),"compiled":False,"main":main.name,"source_sha256":hashlib.sha256(main.read_bytes()).hexdigest(),"engine":engine,"command":cmd}
    output=""
    try:
        binary=shutil.which(cmd[0])
        if not binary: raise FileNotFoundError(cmd[0]+" missing from PATH")
        if engine!="tectonic" and not shutil.which(engine):raise FileNotFoundError(engine+" missing from PATH")
        flag="--version" if engine=="tectonic" else "-v"
        report["driver_version"]=subprocess.check_output([binary,flag],stderr=subprocess.STDOUT,timeout=20).decode(errors="replace").strip()
        proc=subprocess.run(cmd,cwd=main.parent,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
        output=proc.stdout.decode(errors="replace")
        report["returncode"]=proc.returncode
    except (OSError,subprocess.SubprocessError) as exc:
        report["error"]=str(exc)
        output=(getattr(exc,"stdout",None) or b"").decode(errors="replace")
    (out/"console.txt").write_text(output,encoding="utf-8")
    log=out/(main.stem+".log")
    findings=diagnose(log.read_text(errors="replace") if log.is_file() else output)
    pdf=out/(main.stem+".pdf")
    report.update(findings=findings,pdf=pdf.name if pdf.is_file() else None)
    if report.get("returncode")!=0 or not pdf.is_file() or not log.is_file() or findings["fatal"]:
        status="failed"
    elif findings["unresolved"] or findings["rerun"]:
        status="unresolved"
    elif findings["layout"] or findings["glyph"]:
        status="review_layout"
    else: status="compiled"
    if "error" in report and "missing from PATH" in report["error"]:status="not_compiled"
    if report.get("returncode",0)!=0:
        report["error"]=output.strip()[-1000:] or f"Driver exited {report['returncode']}"
    missing_resource=re.search(r"(?i)(only.cached|network.*disabled|bundle.*not.*cached|not cached|LaTeX Error: File .+?\.(?:sty|cls).+?not found|font .+?cannot be found)",output)
    if status=="failed" and missing_resource and not pdf.exists():
        status="not_compiled"
        report["dependency_error"]=missing_resource.group()
    report["compiled"]=bool(pdf.is_file() and report.get("returncode")==0)
    report["status"]=status
    (out/"build.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    return status

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("main",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--engine",required=True,choices=["tectonic","xelatex","pdflatex","lualatex"])
    p.add_argument("--timeout",type=int,default=300)
    a=p.parse_args()
    status=build(a.main,a.out,a.engine,a.timeout)
    print(status)
    raise SystemExit(0 if status in ("compiled","not_compiled") else 1)
