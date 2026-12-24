"""Sanity checks for threshold search, label isolation and complete output."""
import numpy as np
import pandas as pd
from p10_revision import D, DAYS, SEEDS, policy, best, evaluate, verify, wilson

def check():
    rng=np.random.default_rng(314)
    for _ in range(50):
        y=rng.integers(0,2,80)
        s=np.round(rng.uniform(size=80),1)
        val=lambda t:evaluate(y,s>=t)['mcc0']
        assert np.isclose(val(best(y,s)),max(map(val,np.unique(s))))
    assert wilson(0,10)[1]>.10 and wilson(0,45)[1]<.10
    y=np.tile([0,1],50)
    assert verify(y,y*0,y)=='pass'
    assert verify(y[:18],y[:18]*0,y[:18])=='coverage'
    x=rng.normal(size=(300,9))
    s=np.tile([1.,0.],150)
    u,v,t=np.split(np.arange(300),3)
    preds,log=policy(x,s,u,y,v,y,t,'LR',13)
    assert log['action']=='reverse' and log['gate']=='pass'
    assert np.array_equal(preds['policy'],y)
    df=pd.read_csv(D/'runs.csv')
    keys=['day','model','seed','budget','method']
    assert not df.duplicated(keys).any()
    assert len(df)==len(DAYS)*3*len(SEEDS)*2*12
    assert df[['tn','fp','fn','tp']].sum(axis=1).eq(8750).all()
    wide=df.pivot(index=keys[:-1],columns='method',values='mcc0')
    assert (wide.T6+1e-12>=wide.T1).all()
    rejected=df.query("method=='policy' and gate!='pass'").set_index(keys[:-1])
    assert np.allclose(rejected.mcc0,wide.loc[rejected.index,'T1'])
    assert len(pd.read_csv(D/'sensitivity.csv'))==9000
    print('OK',len(df),'temporal rows, 9000 prevalence rows')

if __name__=='__main__':
    check()
