"""Check the portable result envelope; the original case contract takes precedence."""
import json
import sys
from pathlib import Path

def check(result,case,output):
    issues=[]
    if result.get("case_id")!=case.get("case_id") or not result.get("case_id"):
        issues.append("case_id does not match input")
    for k in ("status","sources","uncertainty","changes"):
        if k not in result:issues.append("missing "+k)
    for k in case.get("output_contract",{}).get("required",[]) if isinstance(case.get("output_contract"),dict) else []:
        if k not in result:issues.append("missing original required field "+str(k))
    contract=case.get("output_contract",{})
    custom=contract.get("properties",{}) if isinstance(contract,dict) else {}
    for k in ("sources","uncertainty","changes","artifacts"):
        if k in result and k not in custom and not isinstance(result[k],list):
            issues.append(k+" must be an array unless overridden by case")
    for name in result.get("artifacts",[]) if isinstance(result.get("artifacts"),list) else []:
        if not isinstance(name,str):continue
        f=(output/name).resolve()
        if output.resolve() not in f.parents or not f.is_file():issues.append("missing or external artifact "+name)
    return issues

if __name__=="__main__":
    case,path=map(Path,sys.argv[1:])
    load=lambda f:json.loads(f.read_text(encoding="utf-8-sig"))
    problems=check(load(path),load(case),path.parent)
    print(json.dumps(problems,ensure_ascii=False))
    raise SystemExit(bool(problems))
