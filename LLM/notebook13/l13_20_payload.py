"""Local serialization benchmark on eligible historical summaries only."""
import json,struct,time
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from l13_15_certify import OUT,fitted
from l13_07_models import arrays
from l13_04_factorial import SEEDS

def run():
    A=arrays('A')
    rows=[]
    for seed in SEEDS:
        ids,_,catalog=fitted(A,seed)
        rng=np.random.default_rng(seed)
        for j,s in enumerate(ids):
            messages=[]
            for k in A[3][s[3][:1000]]:
                for l,(score,n,rel) in enumerate(catalog):
                    if l!=j and n[k]>=5:
                        messages.append((l,int(k),float(score[k]),int(n[k]),float(rel),float(rng.uniform(0,48))))
            packet=struct.Struct("!BBfIff")
            for name,encode,decode in [
                ("binary",lambda v:packet.pack(*v),packet.unpack),
                ("json",lambda v:json.dumps(v,separators=(',',':')).encode(),json.loads)]:
                durations=[]
                for repeat in range(6):
                    start=time.perf_counter_ns()
                    wire=[encode(m) for m in messages]
                    recovered=[decode(m) for m in wire]
                    if repeat: durations.append((time.perf_counter_ns()-start)/len(messages)/1000)
                np.testing.assert_allclose(recovered,messages,rtol=1e-6)
                rows.append(dict(seed=seed,recipient=j,encoding=name,reports=len(messages),
                    bytes_total=sum(map(len,wire)),us_per_message=np.median(durations)))
    d=pd.DataFrame(rows)
    d.to_csv(OUT/"payload.csv",index=False)
    for name,g in d.groupby("encoding"):
        print(name,g.bytes_total.sum()/g.reports.sum(),g.bytes_total.mean()/1000,g.us_per_message.median())

if __name__=="__main__":
    with threadpool_limits(limits=1): run()
