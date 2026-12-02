"""Generate a synthetic example, not an official challenge answer."""
import json
from pathlib import Path

def fixture():
    prior="Calibration at constant temperature leaves drift during heating untested."
    own="We recorded calibration offsets during a heating ramp."
    sources={"P":{"kind":"prior","passages":{"Discussion":prior}},"M":{"kind":"own","passages":{"Methods":own}}}
    rows=[("background","Heating introduces a calibration question [1]."),("related","One calibration study held temperature constant [1]."),("gap","Its results leave drift during heating unresolved [1]."),("contribution","Here we record calibration offsets during a heating ramp.")]
    claims=[]
    for role,span in rows:
        e={"source":"M","locator":"Methods","quote":own} if role=="contribution" else {"source":"P","locator":"Discussion","quote":prior,"cite":"[1]"}
        claims.append(dict(id=role,role=role,span=span,evidence=[e]))
    claims[2].update(scope="The cited constant-temperature study",inference="A fixed-temperature experiment did not test a heating ramp.")
    return "\n\n".join(span for _,span in rows),dict(sources=sources,claims=claims)

if __name__=="__main__":
    draft,data=fixture()
    Path("draft.md").write_text(draft,encoding="utf-8")
    Path("ledger.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
