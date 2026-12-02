"""Check supported JSON schema fields and local artifact paths for one result."""
import json
import sys
from pathlib import Path


def kind(value):
    for cls, name in [(bool, "boolean"), (str, "string"), (dict, "object"),
                      (list, "array"), (int, "integer"), (float, "number")]:
        if isinstance(value, cls):
            return name
    return "null"


def inspect(value, spec, path, issues):
    if not isinstance(spec, dict):
        return
    types = spec.get("type", [])
    types = [types] if isinstance(types, str) else types
    actual = kind(value)
    if types and actual not in types and not (actual == "integer" and "number" in types):
        issues.append(f"{path}: expected {types}, found {actual}")
        return
    if "enum" in spec and not any(type(value) is type(item) and value == item for item in spec["enum"]):
        issues.append(f"{path}: outside allowed values")
    if isinstance(value, str) and len(value) < spec.get("minLength", 0):
        issues.append(f"{path}: too short")
    if isinstance(value, dict):
        for field in spec.get("required", []):
            if field not in value:
                issues.append(f"{path}.{field}: missing")
        for field, shape in spec.get("properties", {}).items():
            if field in value:
                inspect(value[field], shape, f"{path}.{field}", issues)
    if isinstance(value, list) and "items" in spec:
        for i, item in enumerate(value):
            inspect(item, spec["items"], f"{path}[{i}]", issues)


def check(result, case, output):
    schema = json.loads(Path(__file__).with_name("result.schema.json").read_text(encoding="utf-8-sig"))
    contract = case.get("output_contract")
    if isinstance(contract, dict) and ("required" in contract or "properties" in contract):
        schema = dict(contract, type="object")
    issues = []
    inspect(result, schema, "$", issues)
    if not isinstance(result, dict):
        return issues
    if "case_id" in case and result.get("case_id") != case["case_id"]:
        issues.append("$.case_id: differs from input")
    artifacts = result.get("artifacts")
    if isinstance(artifacts, list):
        for item in artifacts:
            if isinstance(item, str):
                path = (output / item).resolve()
                if output.resolve() not in path.parents or not path.is_file():
                    issues.append(f"Missing or external artifact: {item}")
    return issues


if __name__ == "__main__":
    case_file, result_file = map(Path, sys.argv[1:])
    def load(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))
    findings = check(load(result_file), load(case_file), result_file.parent)
    print(json.dumps(findings, ensure_ascii=False))
    raise SystemExit(bool(findings))
