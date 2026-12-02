"""Order horizontal positioned lines within page bands."""
from statistics import median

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

