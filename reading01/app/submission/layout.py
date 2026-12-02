"""Geometry in unrotated page coordinates; keep verbatim line strings."""
import re
from collections import Counter
from itertools import groupby
from statistics import median

def box(rows):
    return [min(r[0][0] for r in rows),min(r[0][1] for r in rows),max(r[0][2] for r in rows),max(r[0][3] for r in rows)]

def clusters(values, tol):
    groups=[]
    for x in sorted(values):
        if not groups or x-groups[-1][0]>tol: groups.append([])
        groups[-1].append(x)
    return groups

def gutters(rows,w):
    starts=[median(g) for g in clusters([b[0] for b,t in rows],w*.032) if len(g)>=2]
    cuts=[]
    for left,right in zip(starts,starts[1:]):
        if right-left<w*.17: continue
        xs=range(int(left+w*.09),int(right))
        if not xs: continue
        # Minimize line occupancy; prefer the right end of a broad gutter.
        occupancy=lambda x:sum(b[0]+1<x<b[2]-1 for b,t in rows)
        x=min(xs,key=lambda x:(occupancy(x),abs(x-(right-w*.025))))
        if occupancy(x)<=max(1,len(rows)*.20): cuts.append(x)
    return cuts[:2]

def order(rows,w):
    cuts=gutters(rows,w)
    spans=[r for r in rows if any(r[0][0]<c<r[0][2] for c in cuts)]
    result=[]
    pending=[r for r in rows if r not in spans]
    for span in sorted(spans,key=lambda r:r[0][1])+[None]:
        band=[r for r in pending if span is None or r[0][1]<span[0][1]]
        band_cuts=gutters(band,w) or cuts
        result.extend(sorted(band,key=lambda r:(sum(c<r[0][0] for c in band_cuts),r[0][1],r[0][0])))
        pending=[r for r in pending if r not in band]
        if span: result.append(span)
    return result

def ruled(rows,segments,page):
    """Axis-aligned connected grids. Missing interior separators imply spans."""
    h=[s for s in segments if abs(s[1]-s[3])<1 and abs(s[2]-s[0])>4]
    v=[s for s in segments if abs(s[0]-s[2])<1 and abs(s[3]-s[1])>4]
    if len(h)<2 or len(v)<2:return []
    # Partition on touching rulings, keeping separate tables separate.
    groups=[]
    for line in h+v:
        def touches(s):
            return all(max(min(line[i],line[i+2]),min(s[i],s[i+2]))<=min(max(line[i],line[i+2]),max(s[i],s[i+2]))+1 for i in (0,1))
        neighbors=[g for g in groups if any(touches(s) for s in g)]
        groups=[g for g in groups if g not in neighbors]+[[line]+[s for g in neighbors for s in g]]
    tables=[]
    for g in groups:
        xs=[median(a) for a in clusters([s[0] for s in g if s in v],1)]
        ys=[median(a) for a in clusters([s[1] for s in g if s in h],1)]
        if len(xs)<2 or len(ys)<2:continue
        cells=[]; used=set()
        for i,(top,bottom) in enumerate(zip(ys,ys[1:])):
            for j,(left,right) in enumerate(zip(xs,xs[1:])):
                if (i,j) in used: continue
                end=j+1
                while end<len(xs)-1 and not any(abs(s[0]-xs[end])<1 and min(s[1],s[3])<=(top+bottom)/2<=max(s[1],s[3]) for s in g if s in v):end+=1
                down=i+1
                while down<len(ys)-1 and not any(abs(s[1]-ys[down])<1 and min(s[0],s[2])<=(left+xs[end])/2<=max(s[0],s[2]) for s in g if s in h):down+=1
                used.update((a,b) for a in range(i,down) for b in range(j,end))
                hits=[t for b,t in rows if left<=(b[0]+b[2])/2<xs[end] and top<=(b[1]+b[3])/2<ys[down]]
                cells.append(dict(page=page,row=i,column=j,rowspan=down-i,colspan=end-j,bbox=[left,top,xs[end],ys[down]],anchor=hits,text=" ".join(hits)))
        tables.append(dict(page=page,bbox=[xs[0],ys[0],xs[-1],ys[-1]],anchor=[s for c in cells for s in c["anchor"]],cells=cells,method="rulings"))
    return tables

def aligned(rows,page):
    """Conservative unruled table candidate: same starts + numeric column."""
    bands=clusters([b[1] for b,t in rows],2)
    runs=[]; run=[]
    for g in bands:
        line=sorted([r for r in rows if r[0][1] in g])
        same=not run or (len(line)==len(run[-1]) and all(abs(a[0][0]-b[0][0])<3 for a,b in zip(line,run[-1])) and line[0][0][1]-run[-1][0][0][1]<30)
        if not same or len(line)<2:
            if run:runs.append(run)
            run=[]
        if len(line)>=2:run.append(line)
    if run:runs.append(run)
    out=[]
    for run in runs:
        if len(run)<3 or sum(any(re.search(r"\d",t) and re.fullmatch(r"[±−+\d.eE% -]+",t) for b,t in line) for line in run)<2:continue
        cells=[dict(row=i,column=j,rowspan=1,colspan=1,page=page,bbox=b,text=t,anchor=[t]) for i,line in enumerate(run) for j,(b,t) in enumerate(line)]
        out.append(dict(method="aligned_candidate",page=page,bbox=box(sum(run,[])),anchor=[c["text"] for c in cells],cells=cells))
    return out

def assemble(pages):
    def margin(b,h):
        if b[3]<=h*.09:return "headers"
        if b[1]>=h*.91:return "footers"
    def signature(t):return re.sub(r"\d+","#",t.strip())
    counts=Counter(k for p in pages for k in {(margin(b,p["height"]),signature(t)) for b,t in p["rows"]})
    out=[]
    for n,p in enumerate(pages,1):
        w,h=p["width"],p["height"]; body=[]; raw=p["rows"]
        res=dict(page=n,size=[w,h],headers=[],footers=[],lines=[],formulas=[],needs_visual_review=False)
        for b,t in raw:
            side=margin(b,h)
            if side and counts[side,signature(t)]>=2:res[side].append(dict(page=n,bbox=b,text=t,anchor=t))
            else:body.append((b,t))
        for i,(b,t) in enumerate(order(body,w),1):
            rec=dict(id=f"p{n}-l{i}",page=n,bbox=b,text=t,anchor=t)
            res["lines"].append(rec)
            label=re.search(r"\((\d+[a-z]?)\)\s*$",t)
            unusual=p.get("math_boxes",[])
            if re.search(r"[=∑∫≈≤≥]",t) or (b in unusual and (b[0]>.15*w or b[2]-b[0]<.65*w)):
                res["formulas"].append(dict(rec,raw=t,number=label[1] if label else None,crop=None,ocr=None))
        grids = ruled(body,p.get("segments",[]),n)
        def inside_grid(row):
            bounds = row[0]
            x,y = (bounds[0]+bounds[2])/2,(bounds[1]+bounds[3])/2
            return any(left <= x <= right and top <= y <= bottom
                       for left,top,right,bottom in (grid["bbox"] for grid in grids))
        remaining = [row for row in body if not inside_grid(row)]
        res["tables"] = sorted(grids + aligned(remaining,n),key=lambda table:table["bbox"][1])
        if out and res["lines"] and out[-1]["lines"]:
            prev=out[-1]["lines"][-1]; first=res["lines"][0]
            duplicate=first["text"]==prev["text"]
            indent=prev["bbox"][1]>out[-1]["size"][1]*.75 and first["bbox"][1]<h*.22 and not re.search(r"[.!?。！？:]$",prev["text"]) and first["text"][:1].islower() and first["bbox"][0]<=min(b[0] for b,t in body)+w*.06
            if duplicate or indent:first.update(continues_from=prev["id"],continuation_basis="duplicate" if duplicate else "indent_candidate")
        res["needs_visual_review"]=not body or any("�" in t for _,t in body)
        out.append(res)
    return out
