"""Post hoc service-cost sensitivity. Selection data only for threshold search."""
import numpy as np
import pandas as pd
from l12_06_boundary import OUT, prepare, trial, summarize, external
from l12_07_stability import select_b4


def simulate(data, score, cost, candidates):
    p, y = score(data), data.label.to_numpy()
    runs = pd.concat([trial(p, y, seed, frozen=candidates, cost=cost)
                      for seed in range(42, 62)], ignore_index=True)
    np.testing.assert_allclose(runs.L, runs.threat+runs.disruption+runs.labor)
    return runs


def main():
    OUT.mkdir(exist_ok=True)
    _, test, val, score = prepare()
    cic = external()
    grid = {("B4", i/20) for i in range(21)}
    details, results = [], []
    for cost in (1, 2, 4, 8):
        runs = simulate(val, score, cost, grid)
        tau = select_b4(runs)
        details.append(runs.assign(cost=cost, sample="selection"))
        if tau is None:
            results.append(dict(cost=cost, sample="selection", ok=False))
            continue
        for name, data in (("selection", val), ("UNSW", test), ("CIC", cic)):
            if name == "selection":
                fixed = runs[runs.tau == tau]
            else:
                fixed = simulate(data, score, cost, {("B4", tau)})
                details.append(fixed.assign(cost=cost, sample=name))
            assert len(fixed) == fixed.seed.nunique() == 20
            results.append(dict(cost=cost, sample=name, **summarize(fixed).iloc[0].to_dict()))
    df = pd.DataFrame(results)
    df.to_csv(OUT/"cost_sensitivity.csv", index=False)
    pd.concat(details).to_csv(OUT/"cost_runs.csv", index=False)
    print(df[["cost","sample","tau","C","CA","threat","disruption","labor",
              "L","L95","D95","H95","ok"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
