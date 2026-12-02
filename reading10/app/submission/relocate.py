"""Resolve a quotation in a new version of the same source; preserve ambiguity."""
from layout import order
from anchors import norm

def ordered_blocks(pages):
    return {f"p{p}.b{i}":text for p,page in enumerate(pages,1)
            for i,(_,text) in enumerate(order(page["rows"],page["width"]),1)}

def relocate(old,quote,blocks):
    q=norm(quote)
    hits=[k for k,t in blocks.items() if q and q in norm(t)]
    return dict(old=old,new=hits[0] if len(hits)==1 else None,quote=quote,candidates=hits,status=("confirmed" if hits==[old] else "relocated") if len(hits)==1 else ("ambiguous" if hits else "missing"))
