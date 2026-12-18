"""Paired finite-panel replay only. Never queries a model or reads credentials."""
import json
import numpy as np
import pandas as pd
from l12_10_joint import HERE, OUT, N, replay, stream, KEYS

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    d = pd.read_json(HERE/"out_l12_03/results_366_gemini.jsonl",lines=True,precise_float=True)
    assert d.flow_idx.nunique()==len(d)==366 and d.parse_ok.all()
    gate = d.p_xgb.between(.45,.9)
    assert gate.sum()==200
    np.testing.assert_allclose(d.p_hyb,(d.p_xgb+d.p_llm)/2)
    x = np.column_stack([d.p_xgb,d.p_hyb,d.p_xgb,d.true_label])
    results = []
    for seed in range(7000,7000+N):
        e = list(stream(x,seed,size=len(d)))
        e[4] *= len(d)/10000
        p,h = e[:2]
        calls = (p>=.45)&(p<=.90)
        for m in ("B1","B2","B3","B4"):
            e[0] = np.where(calls,h,p) if m in ("B2","B3") else p
            row = dict(zip(KEYS,replay(*e,0,.55 if m in ("B3","B4") else 1.,0.)[:-1]))
            results.append(dict(model=m,seed=seed,**row))
    tab = pd.DataFrame(results)
    tab.to_csv(OUT/"panel_runs.csv",index=False)
    print(tab.groupby("model").mean().round(4))
    costs = tab.pivot(index="seed",columns="model",values="L")
    for a,b in [("B2","B1"),("B3","B4"),("B3","B2")]:
        delta = (costs[a]-costs[b]).to_numpy()
        boot = np.random.default_rng(42).choice(delta,(10000,N)).mean(axis=1)
        print(a,b,delta.mean(),np.quantile(boot,[.025,.975]))
    def unsupported(r):
        cited = set(r.llm_output["shap_cited_features"])
        return bool(cited - {t["feature"] for t in r.top5_shap})
    print("Calls, latency P95, prompt estimate, SHAP mismatches",
          gate.sum(), d[gate].latency_s.quantile(.95),d[gate].prompt_est_tokens.sum(),
          d[gate].apply(unsupported,axis=1).sum())
