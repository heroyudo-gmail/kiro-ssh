"""Guarded pressure sensitivity and separate service-value scenarios."""
import numpy as np
import pandas as pd
from l12_10_joint import replay,stream,OUT as PREV,summarize,N,KEYS
from l12_14_transfer import OUT


def main():
    OUT.mkdir(exist_ok=True)
    x = np.load(PREV/"D1_arrays.npz")["check"]
    events = []
    rows = []
    for name in ["base","burst","analyst","attack","service","both"]:
        for pol,f in [("B9",2),("B11",5)]:
            values = []
            for seed in range(9000,9200):
                scenario = "asset" if name in ("attack","both") else name
                e = stream(x,seed,scenario)
                sv = np.ones(len(e[0]))
                if name in ("service","both"):
                    sv = np.random.default_rng(50000+seed).choice([.5,1.,2.,4.],len(sv))
                result = replay(*e,f,.31,0.,sv)
                values.append(result)
                events.append(dict(scenario=name,policy=pol,seed=seed,**dict(zip(KEYS,result))))
            rows.append(dict(scenario=name,policy=pol,**summarize(np.array(values))))
    df = pd.DataFrame(rows)
    df.to_csv(OUT/"capacity.csv",index=False)
    pd.DataFrame(events).to_csv(OUT/"capacity_runs.csv",index=False)
    print(df.drop(columns=["set_hit","active"]).round(3).to_string(index=False))
    # One erroneous analyst restriction on a normal flow: three minutes, weight four.
    e = list(stream(x,5,size=1))
    e[0][:] = .5
    e[3][:] = 0
    e[5][:] = 3
    e[-1] = 0.
    r = replay(*e,0,.1,0.,np.array([4.]))
    assert r[3]==3 and np.isclose(r[2],24100.) and r[1]==0
    for seed in (42,3000,9001):
        e = stream(x,seed)
        np.testing.assert_allclose(replay(*e,2,.31,0.),replay(*e,2,.31,0.,np.ones(10000)))
    print("Analyst error and equal service weight checks passed")


if __name__=="__main__":
    main()
