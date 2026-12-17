"""Independent arithmetic and sensitivity checks using saved paired counts."""
import numpy as np
import pandas as pd
from l13_04_factorial import OUT,COST

def check():
    df=pd.read_csv(OUT/"outcomes.csv")
    s=pd.read_csv(OUT/"splits.csv")
    assert (s.groupby(["mode","seed"])[["train","cal","history","test"]].sum().sum(axis=1)==257673).all()
    # 5 and 10 minutes are the two possible restricted miss durations.
    rollback=df.minutes-5*df.miss-5*df.unresolved
    assert (rollback>=df.fp-1e-7).all() and (rollback<=3*df.fp+1e-7).all()
    cost=np.where(df.profile=="equal",1,np.array(COST)[df.client])
    np.testing.assert_allclose(df.loss,500*df.rate+4.5*df.miss+2*cost*rollback,atol=1e-7)
    x=df.query("domain=='UNSW' and mode=='shift' and profile=='varied'")
    a=x.pivot(index=["seed","client"],columns="policy",values="fp")
    b=x.pivot(index=["seed","client"],columns="policy",values="miss")
    rows=[]
    for name,base in [("joint","F0"),("fed_share","F1")]:
        for t_r in (1.,1.1,3.):
            for t_m in (3.,6.,10.):
                change=t_r*(a[base]-a.F3)+t_m*(b[base]-b.F3)
                rows.append(dict(contrast=name,rollback=t_r,miss=t_m,mean=change.mean(),
                                 worst=change.groupby(level=0).min().mean(),harmed=(change<0).mean()))
    pd.DataFrame(rows).to_csv(OUT/"sensitivity.csv",index=False)
    print(pd.DataFrame(rows).round(2))
    z=pd.read_csv(OUT/"paired_loss.csv").query("domain=='UNSW' and mode=='shift' and profile=='varied'")
    print(z.groupby("client")[["joint","fed_share","sharing","dedup"]].mean().round(2))
    print(x.groupby('client')[['rate','available']].mean())
    scores=pd.read_csv(OUT/"paired_loss.csv").query("profile=='varied' and mode=='shift'")
    loo=[]
    for domain,g in scores.groupby("domain"):
        for j in range(4):
            z=g[g.client!=j].groupby("seed").joint.mean()
            loo.append(dict(domain=domain,excluded="ABCD"[j],mean=z.mean(),positive=(z>0).sum()))
    print(pd.DataFrame(loo))
    pd.DataFrame(loo).to_csv(OUT/"leave_one_out.csv",index=False)
    print('Local consistency checks passed.')

if __name__=="__main__":
    check()
