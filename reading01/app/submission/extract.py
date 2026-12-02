"""Extract PDF lines, optional OCR, tables and equation evidence to JSON."""
import os
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from statistics import median
from layout import assemble,order,box

def command(args):
    if not shutil.which(args[0]):raise FileNotFoundError(args[0]+" missing from PATH")
    p=subprocess.run(args,capture_output=True,timeout=90)
    if p.returncode:raise RuntimeError(f"{args[0]} exit {p.returncode}: "+p.stderr.decode(errors="replace")[-500:])
    return p.stdout

def corrupt(rows):
    text="".join(t for b,t in rows)
    return not text.strip() or any(x in text for x in ("�","(cid:","\x00")) or sum("\ue000"<=c<="\uf8ff" for c in text)>len(text)*.03

def ocr(image,width,height,clip):
    # PNG IHDR is big endian and includes the actual rendered pixel dimensions.
    import struct
    pw,ph=struct.unpack(">II",image.read_bytes()[16:24])
    sx,sy=width/pw,height/ph
    data=command(["tesseract",str(image),"stdout","-l",os.environ.get("SKILL_OCR_LANG","eng"),"tsv"]).decode("utf-8")
    groups=defaultdict(list)
    for r in csv.DictReader(io.StringIO(data),delimiter="\t"):
        if r["level"]!="5" or not r["text"].strip():continue
        x,y,w,h=(int(r[k]) for k in ("left","top","width","height"))
        b=[clip[0]+x*sx,clip[1]+y*sy,clip[0]+(x+w)*sx,clip[1]+(y+h)*sy]
        groups[tuple(r[k] for k in ("block_num","par_num","line_num"))].append((b,r["text"]))
    return [(box(rs)," ".join(t for b,t in rs)) for rs in groups.values()],dict(pixel_size=[pw,ph],points_per_pixel=[sx,sy],origin_points=clip)

def poppler(pdf):
    args=["pdftotext","-bbox-layout","-enc","UTF-8",str(pdf),"-"]
    xml=ET.fromstring(command(args))
    out=[]
    for p in xml.findall(".//{*}page"):
        rows=[]
        for line in p.findall(".//{*}line"):
            rows.append(([float(line.get(k)) for k in ("xMin","yMin","xMax","yMax")]," ".join(w.text or "" for w in line.findall("{*}word"))))
        out.append(dict(width=float(p.get("width")),height=float(p.get("height")),rows=rows))
    return out,args

def native(pdf,fitz):
    out=[]
    with fitz.open(pdf) as doc:
        if doc.needs_pass:raise ValueError("encrypted PDF requires password")
        for page in doc:
            lines=[l for b in page.get_text("dict")["blocks"] for l in b.get("lines",[])]
            sizes=[s["size"] for l in lines for s in l["spans"]]
            normal=median(sizes) if sizes else 0
            rows=[]; math=[]; segments=[]
            for line in lines:
                bounds=list(line["bbox"]);spans=line["spans"]
                rows.append((bounds,"".join(s["text"] for s in spans)))
                if any(abs(s["size"]-normal)>1 or re.search("math|symbol",s["font"],re.I) for s in spans):math.append(bounds)
            for path in page.get_drawings():
                for item in path["items"]:
                    if item[0]=="l":segments.append([*item[1],*item[2]])
                    if item[0]=="re":
                        r=item[1]
                        segments.extend([[*a,*b] for a,b in ((r.tl,r.tr),(r.tr,r.br),(r.br,r.bl),(r.bl,r.tl))])
            out.append(dict(width=page.cropbox.width,height=page.cropbox.height,rows=rows,segments=segments,math_boxes=math,rotation=page.rotation))
    return out

def extract(pdf,assets=None):
    pdf=Path(pdf)
    assets=Path(assets) if assets else pdf.with_suffix(".evidence")
    provenance={"coordinate_system":"top-left PDF points; physical page index from 1","tools":{}}
    errors=[]
    result=dict(file=pdf.name,pages=[],status="partial",provenance=provenance,uncertainty=errors)
    if not pdf.is_file():
        errors.append("Input PDF missing: "+str(pdf));return result
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
    except ImportError:fitz=None
    try:
        if fitz:
            data=native(pdf,fitz)
            provenance["tools"]["PyMuPDF"]=dict(version=str(fitz.VersionBind),parameters=["get_text(dict)","get_drawings()"])
        else:
            data,args=poppler(pdf)
            provenance["tools"]["pdftotext"]=dict(parameters=args,version=version("pdftotext","-v"))
    except Exception as e:
        errors.append(f"{type(e).__name__}: {e}");return result
    def render(n,path,clip=None):
        if fitz:
            with fitz.open(pdf) as doc:
                page=doc[n-1];page.set_rotation(0)
                page.get_pixmap(dpi=300,clip=fitz.Rect(clip) if clip else None).save(path)
        else:
            base=["pdftoppm","-f",str(n),"-l",str(n),"-singlefile","-r","300","-png"]
            if clip:
                x,y,X,Y=[round(i*300/72) for i in clip]
                base+=["-x",str(x),"-y",str(y),"-W",str(max(1,X-x)),"-H",str(max(1,Y-y))]
            command(base+[str(pdf),str(path.with_suffix(""))])
            provenance["tools"]["pdftoppm"]=dict(version=version("pdftoppm","-v"),dpi=300)
    for n,p in enumerate(data,1):
        if not corrupt(p["rows"]):continue
        try:
            with tempfile.TemporaryDirectory() as td:
                image=Path(td)/"page.png";render(n,image)
                p["native_rows"]=p["rows"]
                rows,p["transform"]=ocr(image,p["width"],p["height"],[0,0])
                if not rows:raise ValueError("TSV contained no nonempty words")
                p["rows"]=rows
        except Exception as e:errors.append(f"page {n} OCR: {e}")
    result["pages"]=assemble(data)
    for n,(p,res) in enumerate(zip(data,result["pages"]),1):
        res["rotation_degrees"]=p.get("rotation")
        if corrupt(p["rows"]):res["needs_visual_review"]=True
        if "transform" in p:
            res.update(ocr_transform=p["transform"],original_lines=p["native_rows"],needs_visual_review=True)
        for f in res["formulas"]:
            try:
                assets.mkdir(parents=True,exist_ok=True)
                image=assets/(f["id"]+".png");b=f["bbox"]
                render(n,image,b);f["crop"]=str(image)
                rows,transform=ocr(image,b[2]-b[0],b[3]-b[1],b[:2])
                f.update(ocr=" ".join(t for _,t in rows),ocr_transform=transform)
                if not rows:raise ValueError("no recognized equation text")
            except Exception as e:errors.append(f"{f['id']} equation rendition/OCR: {e}")
    if any("transform" in p for p in data) or any(p["formulas"] for p in result["pages"]):
        provenance["tools"]["tesseract"]=dict(version=version("tesseract","--version"),parameters=["stdout","-l",os.environ.get("SKILL_OCR_LANG","eng"),"tsv"],dpi=300)
    if not data:errors.append("No accessible pages")
    result["status"]="partial" if errors else "success"
    return result

def version(name,flag):
    try:
        p=subprocess.run([name,flag],capture_output=True,timeout=8)
        return (p.stdout+p.stderr).decode(errors="replace").splitlines()[0]
    except (OSError,IndexError,subprocess.SubprocessError) as exc:return str(exc)

if __name__=="__main__":
    out=Path(sys.argv[2])
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(extract(sys.argv[1],out.parent/(out.stem+"-crops")),ensure_ascii=False),encoding="utf-8")
