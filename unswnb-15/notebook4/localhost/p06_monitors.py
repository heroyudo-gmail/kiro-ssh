"""Controlled unlabeled monitor comparison. Independent calibration controls."""
from pathlib import Path
import sys
for _rv in (Path(__file__).parent/'_river', Path(__file__).resolve().parents[2]/'notebook3'/'_river'):
    if _rv.is_dir():
        sys.path.insert(0, str(_rv))
        break
import river
from river import drift
import numpy as np
import pandas as pd
from p02_stream import data,windows,SEEDS,OUT
from p04_revision import DEST

# Middle to more conservative, then less conservative. Tie break by list position.
GRID={'W1':[.98,.995,1.,.95,.9],'CUSUM':[2.,3.,5.,1.,.5],
      'ADWIN':[.01,.001,.0001,.05,.2],
      'PH':[4.,6.,10.,3.,2.],'KSWIN':[.01,.005,.001,.05,.1]}
def alarms(name,h,warm,series,seed):
    if name=='ADWIN': model=drift.ADWIN(delta=h,clock=1,min_window_length=5,grace_period=10)
    if name=='PH': model=drift.PageHinkley(min_instances=10,delta=.02,threshold=h,mode='up')
    if name=='KSWIN':model=drift.KSWIN(alpha=h,window_size=30,stat_size=10,seed=seed)
    hits=[];acc=0.
    for j,x in enumerate(np.r_[warm,series]):
        if name=='W1':hit=x>=h
        elif name=='CUSUM':
            acc=max(0,acc+x-.6);hit=acc>h
            if hit:acc=0.
        else:
            model.update(float(x));hit=model.drift_detected
        end=1000+(j-len(warm))*250
        if j>=len(warm) and hit and (not hits or end-hits[-1]>=1250):hits.append(end)
    return hits

def run():
    assert river.__version__=='0.27.0'
    sets=data();x,y,_=sets['c14'];u=sets['uns'][0]
    out=[];tuning=[];log=[]
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        tr,ref,cal,src,ctl=np.split(rng.choice(len(y),71000,replace=False),[30000,35000,47000,53000])
        uns=u[rng.choice(len(u),6000,replace=False)]
        aws=np.vstack([sets[n][0] for n in ['a0','a1']])
        aws=aws[rng.choice(len(aws),6000,replace=False)]
        hold=np.setdiff1d(np.arange(len(y)),np.r_[tr,ref,cal,src,ctl])
        rng.shuffle(hold)
        def score(z):return windows(z,x[ref]).mean(1)
        ref_scores=np.sort(score(x[hold[:18000]]))
        scale=lambda z: np.searchsorted(ref_scores,score(z))/len(ref_scores)
        warm=scale(x[cal])
        tune=[scale(x[hold[k:k+18000]]) for k in [18000,36000,54000]]
        chosen={}
        for name,params in GRID.items():
            rates=[np.mean([len(alarms(name,h,warm,z,seed)) for z in tune]) for h in params]
            best=int(np.argmin(abs(np.array(rates)-1)))
            chosen[name]=params[best]
            tuning.extend((seed,name,h,r,i==best) for i,(h,r) in enumerate(zip(params,rates)))
        additional=u[rng.choice(len(u),12000,replace=False)]
        # Separate draws within each scenario; reuse between scenarios for pairing.
        gradual=x[ctl].copy()
        mask=rng.random(18000)<np.clip((np.arange(18000)-6000)/6000,0,1)
        gradual[mask]=additional[:mask.sum()]
        pool=hold[72000:]
        prior=np.r_[rng.choice(pool[y[pool]==1],6000,replace=False),rng.choice(pool[y[pool]==0],6000,replace=False)]
        rng.shuffle(prior)
        cases={'stable':(x[ctl],[]),'sudden':(np.vstack([x[src],additional]),[6000]),
               'gradual':(gradual,[6000]),'recurring':(np.vstack([x[src],uns,x[ctl[:6000]]]),[6000,12000]),
               'prior':(np.vstack([x[src],x[prior]]),[6000]),
               'cross':(np.vstack([x[src],uns,aws]),[6000,12000])}
        for case,(stream,bounds) in cases.items():
            series=scale(stream)
            for name,h in chosen.items():
                hits=alarms(name,h,warm,series,seed)
                log.append((seed,name,case,h,len(hits),sum(k<=6000 for k in hits),' '.join(map(str,hits))))
                for b in bounds:
                    lag=next((k-b for k in hits if b<k<=b+6000),np.nan)
                    out.append((seed,name,case,b,lag))
        print(seed,chosen,flush=True)
    DEST.mkdir(exist_ok=True)
    pd.DataFrame(tuning,columns=['seed','monitor','h','cal_alarms','chosen']).to_csv(DEST/'tuning.csv',index=False)
    a=pd.DataFrame(out,columns=['seed','monitor','scenario','start','lag'])
    a.to_csv(DEST/'lags.csv',index=False)
    b=pd.DataFrame(log,columns=['seed','monitor','scenario','h','n','early','ends'])
    b.to_csv(DEST/'alarms.csv',index=False)
    print(b.query("scenario=='stable'").groupby('monitor').n.mean())
    print(a.groupby(['monitor','scenario','start']).lag.agg(['count','median']).unstack('monitor').to_string())
if __name__=='__main__':run()
