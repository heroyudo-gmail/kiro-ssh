"""Post hoc trigger sensitivity, without using target labels or choosing a winner."""
from p21_compare import OUT, ALL, CACHE, SEEDS, DEST, windows, alarms, np, pd

def run():
    x=np.load(OUT/'c14.npz')['x']
    rows=[]
    for seed in SEEDS:
        tr,ref,cal=np.split(np.random.default_rng(seed).choice(len(x),71000,replace=False),[30000,35000,47000])[:3]
        base=np.sort(windows(x[cal],x[ref]).mean(1))
        scale=lambda v:np.searchsorted(base,v,side='right')/len(base)
        scores=scale(windows(x[cal],x[ref]).mean(1))
        for day in ALL:
            with np.load(CACHE/f'{day}.npz') as a:
                target=scale(windows(a['x'],x[ref]).mean(1))
                end=a['end']
            for method,params in [('ADWIN',[.002,.01,.05,.2]),('PH',[2.,4.,6.,10.])]:
                for h in params:
                    events=alarms(method,h,scores,target,seed)
                    eligible=[t for t in events if t+250<len(end) and end[t+249]<end[-1]]
                    rows.append(dict(day=day,seed=seed,method=method,parameter=h,
                                     alarms=len(events),eligible=len(eligible)))
    d=pd.DataFrame(rows)
    assert len(d)==280
    d.to_csv(DEST/'alarm_check.csv',index=False)
    print(d.groupby(['method','parameter'])[['alarms','eligible']].sum())
if __name__=='__main__':run()
