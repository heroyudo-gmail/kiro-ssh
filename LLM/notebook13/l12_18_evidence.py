"""Exact identifier support in historical prompt fields, not semantic correctness."""
import json
import re
import pandas as pd
from l12_14_transfer import OUT, HERE

def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    def ids(s):
        return set(re.findall(r"\bCVE-\d{4}-\d{4,}\b",str(s).upper()))
    with (HERE/"out_l12_03/results_366_gemini.jsonl").open(encoding="utf8") as f:
        for r in map(json.loads,f):
            offered = ids([c["cve_hint"] for c in r["cti_candidates"]])
            cited = ids(r["llm_output"]["cve_references"])
            names = set(r["llm_output"]["shap_cited_features"])
            given = {x["feature"] for x in r["top5_shap"]}
            rows.append(dict(flow_idx=r["flow_idx"],gate=.45<=r["p_xgb"]<=.90,
                cited=len(cited),matched=len(cited & offered),unmatched=len(cited-offered),
                features=len(names),outside=len(names-given)))
    data = pd.DataFrame(rows)
    assert data.flow_idx.nunique()==366
    data.to_csv(OUT/"evidence.csv",index=False)
    for d in (data,data[data.gate]):
        print(len(d),sum(d.cited>0),d[["cited","matched","unmatched","features","outside"]].sum().to_dict())

if __name__=="__main__":
    main()
