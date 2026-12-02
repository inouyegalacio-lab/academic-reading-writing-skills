"""Offline installed-skill smoke test on synthetic inputs."""
from pathlib import Path
import tempfile,json,os
with tempfile.TemporaryDirectory() as td:
    from extract import extract
    from layout import order
    assert extract(Path(td)/"missing-input.pdf")["status"]=="partial"
    rows=[([x,y,x+30,y+8],(x,y)) for y in (25,50) for x in (10,135)]
    assert [t for _,t in order(rows,240)]==[(10,25),(10,50),(135,25),(135,50)]
print("PASS: installed reading01 entry points on synthetic inputs")
