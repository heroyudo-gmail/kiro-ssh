"""Independent checks of conformal sets, ID joins, equal budgets and retained errors."""
from p03_fit import *
def check():
    df=pd.read_csv(OUT/'metrics.csv').set_index(['s','seed','policy','budget'])
    b=pd.read_csv(OUT/'bootstrap.csv')
    assert len(b)==36 and df.index.is_unique
    for (src,tgt),s in SCEN.items():
        with np.load(DATA/f'{tgt}test.npz') as test:
            y=test['y'];ids=test['ids']
        n=len(y)
        for seed in SEEDS:
            with np.load(CACHE/f'{s}_{seed}.npz') as obj:
                assert np.array_equal(obj['ids'],ids)
                err=(obj['p']>=.5)!=y
                for j,rank in enumerate(obj['ranks']):
                    if rank.min()<0:continue
                    v=df.loc[s,seed,f'P{j}',10]
                    assert err[rank>=n//10].sum()==v.fp+v.fn
                    assert (rank<n//10).sum()==n//10
    for src in [17,18]:
        x,y,med,f,c,m=split(src)
        gb=xgb.XGBClassifier(n_estimators=60,max_depth=5,learning_rate=.1,subsample=.85,colsample_bytree=.85,tree_method='hist',random_state=42,n_jobs=5).fit(x[f],y[f])
        p=gb.predict_proba(x[c])[:,1].astype(float)
        non=np.where(y[c]==1,1-p,p)
        threshold=np.sort(non)[int(np.ceil(.9*(len(c)+1)))-1]
        for tgt in [17,18,19]:
            with np.load(CACHE/f'{SCEN[src,tgt]}_42.npz') as d:
                x,_,_=read(str(tgt)+'test')
                pt=gb.predict_proba(np.where(np.isnan(x),med,x))[:,1].astype(float)
                np.testing.assert_array_equal(pt,d['p'])
                np.testing.assert_array_equal(np.column_stack([pt,1-pt])<=threshold,d['pi']>.1)
    print('Verified 30 panels, equal budgets, retained errors and independent seed-42 conformal quantiles.')
if __name__=='__main__':check()
