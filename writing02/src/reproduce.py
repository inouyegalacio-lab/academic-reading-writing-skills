from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app/submission"))
from polish import apply
def check(old,new,protect=()):
    text="Start. "+old+" End."
    edit=dict(start=7,end=7+len(old),before=old,after=new,type="grammar",reason="fixture",protect=protect)
    result,log,flags=apply(text,[edit])
    assert result=="Start. "+new+" End." and len(log)==1
    return {x["check"] for x in flags}
assert not check("Samples was stable.","Samples were stable.")
assert "quantities" in check("3 mV","3 mg")
assert "references" in check("Fig. 2a","Fig. 2b")
assert "qualifiers" in check("可能降低","降低")
assert "protected" in check("CO was observed.","Co was observed.",["CO"])
try: apply("text",[dict(start=0,end=4,before="past",after="next",type="grammar",reason="test")])
except ValueError: pass
else: raise AssertionError("stale source accepted")
print("PASS: minimal edit and unchanged context; altered unit, figure panel, Chinese hedge, protected term and stale source detected.")
from review import assemble,grammar_candidates
from copy import deepcopy
import json
old="Samples was stable.\r\n压力可能为 3 mPa。\r\nThe readout was noisy."
sent=old.split("\r\n")
plan=dict(case_id="local-fixture",file="fixture.txt",sentences=[],glossary=[dict(preferred="signal",variants=["readout"])])
cursor=0
for i,t in enumerate(sent):
    plan["sentences"].append(dict(id=str(i),locator=f"P{i+1}",start=cursor,end=cursor+len(t),before=t))
    cursor+=len(t)+2
plan["sentences"][0].update(after=sent[0].replace("was","were"),type="agreement",reason=grammar_candidates(sent[0])[0]["reason"])
plan["sentences"][1].update(after="压力为 3 MPa。",type="style",reason="Fixture injects lost hedge and changed pressure unit")
body,res=assemble(old,plan)
assert body=="Samples were stable.\r\n"+sent[1]+"\r\n"+sent[2]
assert [r["status"] for r in res["changes"]]==["edited","held","unchanged"]
assert {f.get("check") for f in res["uncertainty"]}>={"quantities","qualifiers"}
assert res["uncertainty"][-1]["variant"]=="readout" and res["status"]=="partial"
raw=old.replace(sent[0],plan["sentences"][0]["after"]).replace(sent[1],plan["sentences"][1]["after"])
for label,base,actual in [("Hedge and pressure unit retained",sum(t in raw for t in ("可能","mPa")),sum(t in body for t in ("可能","mPa"))),("Unchanged sentence with terminology drift flagged",0,sum(f.get("variant")=="readout" for f in res["uncertainty"]))]:
    expected=2 if label.startswith("Hedge") else 1
    assert actual==expected
    print("COMPARE",json.dumps(dict(target=label,baseline=base,actual=actual,reference=expected)))
p=deepcopy(plan);del p["sentences"][1]
try:assemble(old,p)
except ValueError:pass
else:raise AssertionError("Coverage hole accepted")
import tempfile,subprocess
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp);(t/"source.txt").write_bytes(old.encode());(t/"plan.json").write_text(json.dumps(plan))
    subprocess.run([sys.executable,"-B","-S",str(Path(__file__).resolve().parents[1]/"app/submission/review.py"),str(t/"source.txt"),str(t/"plan.json"),str(t/"out")],check=True)
    assert (t/"out/polished.txt").read_bytes()==body.encode()
print("PASS: complete bilingual fixture, coverage and official-style CLI round trip.")
p=dict(case_id="formula",file="s",sentences=[dict(id="s",locator="p1",start=0,end=5,before="$x_1$",after="$x_2$",type="style",reason="Synthetic corruption")])
checked,res=assemble("$x_1$",p)
assert checked=="$x_1$" and any(f.get("check")=="protected" for f in res["uncertainty"])
print("PASS: altered inline formula held out of final text.")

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

assert "comparisons" in check("x ≤ 3 mV","x ≥ 3 mV")
assert "comparisons" not in check("x ≤ 3 mV was sufficient.","x ≤ 3 mV sufficed.")
