"""Static literal TeX label/reference scan. Does not expand macros."""
import re
from pathlib import Path
def inspect_tex(main):
    root=main.resolve().parent
    queue=[main];visited=set();labels=[];refs=[];missing=[]
    while queue:
        p=queue.pop().resolve()
        if p in visited:continue
        if root not in p.parents or not p.is_file():
            missing.append(str(p));continue
        visited.add(p)
        raw = p.read_text(encoding="utf-8",errors="replace")
        # Consume a control symbol before deciding whether a percent starts a comment.
        text = re.sub(r"\\[^\n]|%[^\n]*",
                      lambda match: "" if match[0].startswith("%") else match[0],raw)
        labels+=re.findall(r"\\label\{([^{}]+)\}",text)
        refs+=re.findall(r"\\(?:ref|eqref|autoref)\{([^{}]+)\}",text)
        for name in re.findall(r"\\(?:input|include)\{([^{}]+)\}",text):
            target=root/name;queue.append(target if target.suffix else target.with_suffix(".tex"))
    return dict(undefined=sorted(set(refs)-set(labels)),duplicates=sorted({l for l in labels if labels.count(l)>1}),missing_inputs=missing,files=len(visited))
