"""Regression checks and paired Monte Carlo effects from the second revision."""
from importlib.metadata import version
import numpy as np
import pandas as pd
from l12_06_boundary import prepare, trial
from l12_10_joint import OUT, replay, stream, KEYS, upper, N, FAMILIES

def main():
    print("numba",version("numba"))
    _,_,v,score = prepare()
    a = np.load(OUT/"D1_arrays.npz")["search"]
    np.testing.assert_allclose(a[:,0],score(v))
    for seed in (42,1000,3000):
        old = trial(a[:,0],a[:,3],seed,frozen={("B4",.55)}).iloc[0]
        r = replay(*stream(a,seed),0,.55,0.)
        np.testing.assert_allclose(r[:6],old[["C","CA","L","D","H","wait"]].astype(float))
    rows = []
    for mode in ("D1","D2"):
        raw = np.load(OUT/f"{mode}_fixed.npz")
        cv = pd.read_csv(OUT/f"{mode}_grid.csv")
        assert len(cv)==101*len(FAMILIES)
        assert np.load(OUT/f"{mode}_search.npy").shape==(505,N,len(KEYS))
        for domain in ("check","UNSW","CIC","novel"):
            x = raw[f"{domain}_base_B4"]
            np.testing.assert_allclose(x,raw[f"{domain}_base_B5"])
            y = raw[f"{domain}_base_B9"]
            for i in range(5):
                diff = y[:,i]-x[:,i]
                means = np.random.default_rng(42).choice(diff,(10000,N)).mean(axis=1)
                low,high = np.quantile(means,[.025,.975])
                rows.append(dict(detector=mode,domain=domain,metric=KEYS[i],
                                 delta=diff.mean(),low=low,high=high))
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"B9_minus_B4.csv",index=False)
    print(df.head().round(4))
    assert upper(0)<.05 and upper(10)>.05
    panel = pd.read_csv(OUT/"panel_runs.csv")
    assert len(panel)==800 and panel.groupby("seed").model.nunique().eq(4).all()
    maps = pd.read_csv(OUT/"map.csv")
    assert len(maps)==98
    print("checks passed")

if __name__=="__main__":
    main()
