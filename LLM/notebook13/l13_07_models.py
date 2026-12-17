"""Rebuild heterogeneous partitions. Cache training weights separately from testing."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threadpoolctl import threadpool_limits
import numpy as np
import pandas as pd
from scipy.special import expit
from l13_04_factorial import HERE,load,train

OUT=HERE/"out_l13_07"
CACHE=OUT/"cache"

def split(A,seed):
    X,Y,h,K=A
    rng=np.random.default_rng(seed)
    _,inv=np.unique(h,return_inverse=True)
    stage=rng.choice(4,inv.max()+1,p=[.55,.15,.1,.2])[inv]
    u=rng.random(len(h))
    client=np.where(u<.6,np.digitize(X[:,1],[.2,.55,.9]),rng.integers(4,size=len(h)))
    return rng,[[np.flatnonzero((client==j)&(stage==t)) for t in range(4)] for j in range(4)]

def prepare():
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    for prefix,data in zip("AB",load()):
        for i,z in enumerate(data):
            np.save(CACHE/f"{prefix}{i}.npy",z)

def arrays(prefix):
    return tuple(np.load(CACHE/f"{prefix}{i}.npy",mmap_mode="r") for i in range(4))

def fit(seed):
    with threadpool_limits(limits=1):
        A=arrays("A")
        X,Y=A[:2]
        _,ids=split(A,seed)
        pools=[(X[s[0]],Y[s[0]]) for s in ids]
        local,fed=train(pools)
        w=np.zeros(X.shape[1])
        x,y=[np.concatenate(v) for v in zip(*pools)]
        for step in range(90):
            w-=.6*(x.T@(expit(x@w)-y)/len(y)+.001*w)
        np.savez(CACHE/f"weights{seed}.npz",local=local,fed=fed,central=w)
        return seed

if __name__=="__main__":
    prepare()
    with threadpool_limits(limits=1), ThreadPoolExecutor(4) as pool:
        for seed in pool.map(fit,range(1300,1320)):
            print(seed,flush=True)
