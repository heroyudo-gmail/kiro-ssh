"""Checks the data boundaries, replayed checkpoints and delayed-label design."""
from forecast import *
from experiment import panel
from models import prob,ig,compare
from scipy.stats import wasserstein_distance
import hashlib
def check(scens=SCEN,seeds=SEEDS):
    manifest=pd.read_csv(OUT/'manifest.csv',dtype={'id':'uint64'})
    assert manifest.id.is_unique
    results=[]
    for sc in scens:
        data=panel(sc)
        with np.load(OUT/f'{sc}_ids.npz') as ids:
            used=np.concatenate([ids[k].ravel() for k in ids.files])
            assert len(used)==len(np.unique(used))==120000
            for c in range(1,4):
                for r in ('fit','test'):
                    assert np.array_equal(ids[f'{c}_{r}'],data[c,r,'ids'])
                    subset=manifest[(manifest.c==c)&(manifest.part==r)]
                    assert np.isin(ids[f'{c}_{r}'],subset.id).all()
        for seed in seeds:
            dest=OUT/f'{sc}_{seed}'
            signals=pd.read_csv(dest/'signals.csv')
            performance=pd.read_csv(dest/'performance.csv')
            assert len(signals)==54 and len(performance)==339
            assert signals.valid.min()==256 and not signals.isna().any().any()
            with np.load(dest/'predictions.npz') as pred:
                assert len(pred.files)==339
                for row in performance.itertuples():
                    p=pred[f'{row.c}_{row.phase}_{row.model}']
                    y=data[row.c,'test','y'][row.phase-1]
                    assert np.isfinite(p).all() and np.isclose(((p-y)**2).mean(),row.brier,atol=1e-7)
                    assert row.fn==((p<.5)&(y==1)).sum()
                    assert row.fp==((p>=.5)&(y==0)).sum()
                for t in [1,10,19]:
                    with np.load(dest/f'phase_{t}.npz') as d:
                        for c in range(1,4):
                            for j in range(5):
                                i=c if j in (1,3) else 1
                                w=[d[f'{i}_{j}_{k}'] for k in range(6)]
                                v=prob(w,data[c,'test'][t])
                                np.testing.assert_allclose(v,pred[f'{c}_{t+1}_{j}'],atol=1e-6)
                                if j==2 and t<19:
                                    np.testing.assert_allclose(prob(w,data[c,'test'][t+1]),pred[f'{c}_{t+2}_5'],atol=1e-6)
                                if j==0:
                                    a,_=ig(w,data[c,'anchor'][:16],data[c,'base'])
                                    if t==1:
                                        data[c,seed,'ig']=a
                                    else:np.testing.assert_array_equal(a,data[c,seed,'ig'])
            frame=design(signals,performance)
            # Replacing all labels newer than the cutoff cannot affect a prediction.
            for t in [10,15,19]:
                fake=performance.copy()
                fake.loc[fake.phase>=t,'brier']=.9999
                altered=design(signals,fake)
                def use(f):
                    return ridge(f[f.phase<=t-1],f[f.t==t],sets[4]+['client1','client2'],10)
                np.testing.assert_array_equal(use(frame),use(altered))
            results.append([sc,seed,'passed'])
    pd.DataFrame(results,columns=['scenario','seed','status']).to_csv(OUT/'checks.csv',index=False)
    print('Checked',len(results),'runs')
if __name__=='__main__':
    with threadpool_limits(limits=1):check()
