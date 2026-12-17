"""Local review diagnostics only. No policy reselection or external services."""
import hashlib
from pathlib import Path
import platform
from importlib.metadata import version

import numpy as np
import pandas as pd
from scipy.stats import beta

from l12_06_boundary import ROOT, FEATURES, LIMIT, prepare, trial


def audit_data(out):
    frames = []
    manifest = []
    for split, role in (("testing", "development"), ("training", "evaluation")):
        path = ROOT / "unswnb-15/data" / f"UNSW_NB15_{split}-set.csv"
        data = pd.read_csv(path)
        frames.append(data)
        manifest.append(dict(file=path.name, role=role, rows=len(data),
                             attacks=int(data.label.sum()),
                             sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    pd.DataFrame(manifest).to_csv(out/"local_files.csv", index=False)
    a, b = frames
    assert a.columns.equals(b.columns)
    overlap = []
    for keys in [FEATURES, a.columns.difference(["id","attack_cat","label"]).tolist()]:
        assert not a[keys].isna().any().any() and not b[keys].isna().any().any()
        ref = a[keys].drop_duplicates()
        m = b.merge(ref, on=keys, how="inner", validate="many_to_one")
        overlap.append(dict(features=len(keys), matched_rows=len(m),
                            unique_patterns=len(m[keys].drop_duplicates()),
                            evaluation_rows=len(b), share=len(m)/len(b)))
    pd.DataFrame(overlap).to_csv(out/"overlap.csv", index=False)
    print(overlap)


def audit_runs(out):
    _, _, val, score = prepare()
    p, y = score(val), val.label.to_numpy()
    runs = pd.concat([trial(p,y,s,servers=4,frozen={("B4",.55)},cost=2.)
                      for s in range(1000,1200)], ignore_index=True)
    assert runs.seed.nunique() == len(runs) == 200
    for k, limit in LIMIT.items():
        runs["fail_"+k] = runs[k] > limit
    runs["joint_failure"] = runs[["fail_"+k for k in LIMIT]].any(axis=1)
    runs.to_csv(out/"frozen_b4.csv", index=False)
    n, failures = len(runs), int(runs.joint_failure.sum())
    upper = beta.ppf(.95, failures+1, n-failures) if failures<n else 1.
    summary = dict(n=n, failures=failures, rate=failures/n,
                   upper_one_sided_95=upper, coverage_pct=runs.C.mean(),
                   **{k+"_p95":runs[k].quantile(.95) for k in LIMIT})
    print(summary)
    pd.DataFrame([summary]).to_csv(out/"summary.csv",index=False)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "out_l12_09"
    out.mkdir(exist_ok=True)
    versions = dict(python=platform.python_version())
    versions.update({k:version(k) for k in ("numpy","pandas","scipy","scikit-learn","xgboost","matplotlib")})
    pd.DataFrame([versions]).to_csv(out/"versions.csv",index=False)
    audit_data(out)
    audit_runs(out)
