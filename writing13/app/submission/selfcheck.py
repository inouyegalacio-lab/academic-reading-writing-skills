"""Offline installed-skill smoke test on synthetic inputs."""
from pathlib import Path
import tempfile,json,os
with tempfile.TemporaryDirectory() as td:
    from static_check import inspect_tex
    from pathlib import Path
    stats=inspect_tex(Path(__file__).with_name("example.tex"))
    assert not stats["undefined"] and not stats["duplicates"]
    from texbuild import build
    from unittest.mock import patch
    with patch.dict(os.environ,PATH=""):
        out=Path(td)/"out"
        assert build(Path(__file__).with_name("example.tex"),out,"tectonic",30)=="not_compiled"
        assert not json.loads((out/"build.json").read_text())["compiled"]
print("PASS: installed writing13 entry points on synthetic inputs")
