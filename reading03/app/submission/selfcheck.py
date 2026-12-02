"""Offline installed-skill smoke test on synthetic inputs."""
from pathlib import Path
import tempfile,json,os
with tempfile.TemporaryDirectory() as td:
    from sentences import align
    from audit import audit
    rows=align([{"page":1,"paragraph":"P1","source":"It rose. It fell.","target":"升高。降低。"}])
    assert len(rows)==2 and rows[1]["id"]=="P1.s2"
    ledger={"source":[{"id":"p1","text":"3 mg","locator":"p1"}],"translation":[{"id":"p1","text":"4 mg"}]}
    assert any(issue["kind"]=="numbers" for issue in audit(ledger))
print("PASS: installed reading03 entry points on synthetic inputs")
