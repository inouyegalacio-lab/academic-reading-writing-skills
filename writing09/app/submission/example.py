"""Synthetic example; run in a scratch directory."""
import json
from pathlib import Path

def fixture(root):
    record={"R1":{"train":{"requested":32,"actual":16,"other":24},"test":{"actual":8}}}
    (root/"example-record.json").write_text(json.dumps(record),encoding="utf-8")
    def ref(path,kind):
        return {"file":"example-record.json","pointer":path,"kind":kind}
    template={"run":"R1","name":"batch_size","object":"loader","unit":"samples"}
    rows=[dict(template,phase="train",sources=[ref("/R1/train/requested","configured"),ref("/R1/train/actual","effective")]),dict(template,phase="test",sources=[ref("/R1/test/actual","effective")])]
    return rows

if __name__=="__main__":
    Path("plan.json").write_text(json.dumps(fixture(Path(".")),indent=2),encoding="utf-8")
