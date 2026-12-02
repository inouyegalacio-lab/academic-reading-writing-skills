from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from layout import order,assemble

def rows(cols):
    return [([x,y,x+40,y+8],f"{col}{i}") for i,y in enumerate((75,95,115)) for col,x in enumerate(cols)]
for cols in ((18,195),(18,130,245)):
    raw=rows(cols)
    actual=[t for b,t in order(raw,360)]
    expected=[f"{j}{i}" for j in range(len(cols)) for i in range(3)]
    assert actual==expected
    print("COMPARE",json.dumps(dict(target=f"{len(cols)}-column correct positions",baseline=sum(r[1]==t for r,t in zip(raw,expected)),actual=len(actual),reference=len(expected))))
raw=rows((18,195))+[([8,1,115,8],"Journal 1"),([8,392,15,398],"1")]
page=dict(width=360,height=400,rows=raw)
a,b=assemble([page,page])
assert a["headers"][0]["anchor"]=="Journal 1" and b["footers"][0]["page"]==2 and len(a["lines"])==6
grid=dict(width=200,height=200,rows=[([15,15,55,22],"Mass (mg)"),([15,45,30,50],"3")],segments=[(10,y,100,y) for y in (10,35,60)]+[(x,10,x,60) for x in (10,100)]+[(65,35,65,60)])
cells=assemble([grid])[0]["tables"][0]["cells"]
assert [c["text"] for c in cells]==["Mass (mg)","3",""] and cells[0]["colspan"]==2
assert cells[-1]["bbox"]==[65,35,100,60]
print("PASS synthetic column order, repeated margins and ruled table evidence")

from extract import extract,corrupt
from tempfile import TemporaryDirectory
with TemporaryDirectory() as td:
    td=Path(td);assert extract(td/"missing.pdf")["status"]=="partial"
    try:
        import pymupdf as fitz
    except ImportError:
        try: import fitz
        except ImportError: fitz=None
    if fitz is None:
        print("SKIP real PDF integration: PyMuPDF (pymupdf/fitz) unavailable; geometry assertions ran.")
    else:
        doc=fitz.open()
        pg=doc.new_page(width=360,height=400)
        for b,t in rows((18,195)):pg.insert_text((b[0],b[1]),t)
        pg=doc.new_page(width=360,height=400)
        for x1,y1,x2,y2 in grid["segments"]:pg.draw_line((x1,y1),(x2,y2))
        pg.insert_text((15,26),"Mass (mg)",fontsize=8)
        pg.insert_text((15,50),"3",fontsize=8)
        doc.save(td/"sample.pdf");doc.close()
        result=extract(td/"sample.pdf",td/"evidence")
        assert result["pages"][0]["lines"][1]["text"]=="01"
        assert result["pages"][1]["tables"][0]["cells"][0]["colspan"]==2
        print("PASS native PDF extraction: two-column reading order and merged header")
assert corrupt([]) and corrupt([([0,0,1,1],"(cid:123)")])
raw=rows((18,130,245))
barrier=([15,88,339,94],"全宽标题")
n=assemble([dict(width=360,height=400,rows=raw+[barrier])])[0]
assert [l["text"] for l in n["lines"]][:4]==["00","10","20","全宽标题"]
p1=dict(width=360,height=400,rows=[([18,330,165,341],"we measured")])
p2=dict(width=360,height=400,rows=[([20,36,185,48],"the offset.")])
assert assemble([p1,p2])[1]["lines"][0]["continues_from"]=="p1-l1"
assert assemble([dict(width=200,height=200,rows=[([50,50,145,62],"αᵢ = β² (3)")])])[0]["formulas"][0]["number"]=="3"

# TSV fixtures exercise mapping arithmetic, not recognition accuracy.
from unittest.mock import patch
import struct
import extract as ex
with TemporaryDirectory() as td:
    png=Path(td)/"fixture.png";png.write_bytes(b"\0"*16+struct.pack(">II",200,100))
    tsv="level\tblock_num\tpar_num\tline_num\tleft\ttop\twidth\theight\ttext\n5\t1\t1\t1\t20\t10\t40\t10\talpha"
    with patch.object(ex,"command",return_value=tsv.encode()):
        rr,tr=ex.ocr(png,100,50,[3,7])
    assert rr==[([13,12,33,17],"alpha")] and tr["points_per_pixel"]==[.5,.5]

import os,subprocess
with TemporaryDirectory() as td:
    td=Path(td);pdf=td/"unreadable.pdf";pdf.write_bytes(b"%PDF-1.4\n")
    output=td/"out.json"
    env=dict(os.environ,PATH="")
    proc=subprocess.run([sys.executable,"-B","-S",str(Path(__file__).resolve().parents[1]/"app/submission/extract.py"),str(pdf),str(output)],env=env)
    payload=json.loads(output.read_text(encoding="utf8"))
    assert proc.returncode==0 and payload["status"]=="partial" and "pdftotext" in payload["uncertainty"][0]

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

if fitz:
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp);doc=fitz.open()
        pg=doc.new_page(width=220,height=220)
        pg.insert_text((45,65),"x = 3 (1)")
        doc.new_page(width=220,height=220)
        doc.save(tmp/"mixed.pdf");doc.close()
        with patch.dict(os.environ,PATH=""):
            res=extract(tmp/"mixed.pdf",tmp/"crops")
        eq=res["pages"][0]["formulas"][0]
        assert eq["raw"]=="x = 3 (1)" and eq["number"]=="1" and Path(eq["crop"]).stat().st_size>0
        assert eq["ocr"] is None and res["status"]=="partial" and any("page 2 OCR" in u for u in res["uncertainty"])
        print("PASS actual formula crop and explicit page-level OCR dependency failure")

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

from layout import aligned
def sample_grid(values):
    return [([x, y, x+20, y+8], value) for y, pair in enumerate(values,10)
            for x,value in zip((10,100),pair)]
def spaced_grid(values):
    return [([b[0],b[1]*12,b[2],b[1]*12+8],t) for b,t in sample_grid(values)]
assert not aligned(spaced_grid([("A","-"),("B","-"),("C","-")]),1)
assert aligned(spaced_grid([("item","mass"),("B","2"),("C","3")]),1)

both = dict(grid,rows=grid["rows"] + [
    ([x,y,x+18,y+7],t) for y,pair in [(110,("Sample","Yield")),(123,("A","12")),(136,("B","15"))]
    for x,t in zip((12,78),pair)])
tables = assemble([both])[0]["tables"]
assert [t["method"] for t in tables] == ["rulings","aligned_candidate"]
assert tables[1]["anchor"] == ["Sample","Yield","A","12","B","15"]
