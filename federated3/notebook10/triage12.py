from detect12 import *
from ranking import evaluate
def execute(panel):
    m,d,cal=joblib.load(out/'models12.joblib')
    if panel=='sample':
        z=pd.read_pickle(out/'external.pkl')
        x=pd.read_pickle(out/'aligned.pkl')
        old=z.p.values
    else:
        x=z=pd.read_pickle(out/(panel+'_full.pkl'))
        old=predict(m,x)
    z=z.copy();z['D0']=old;z['D2']=predict(d,x)
    z=z.sort_values('start')
    key=['peer','asset','family']
    y=z[z.y].copy()
    y['cut']=y.groupby(key).start.diff().gt(1800)
    y['segment']=y.groupby(key).cut.cumsum()
    y['eid']=y.groupby(key+['segment']).ngroup()+1
    z['eid']=y.eid.reindex(z.index,fill_value=0)
    origin=z.start.min()//300*300
    truth={e:(at-origin,1,1) for e,at in y.groupby('eid').start.min().items()}
    N=int(np.ceil((z['at'].max()-origin)/300))
    rows=[]
    for j,(column,h) in enumerate([('D0',.7),('D0',cal[0][1]),('D2',cal[1][1])]):
        a=z[z[column]>=h].sort_values('at',kind='stable').copy()
        a['t']=np.maximum(1,np.ceil((a['at']-origin)/300)).astype(int)
        g=a.groupby(['t','asset','peer','port','Protocol'],sort=False)
        b=a.loc[g[column].idxmax()].copy()
        b['n']=g.size().values;b['at']=g['at'].min().values
        batches=[[] for _ in range(N)]
        for t,at,p,n,e in b[['t','at',column,'n','eid']].itertuples(index=False,name=None):
            batches[t-1].append((at-origin,p,n,e,1,0,.5,.5,0))
        r=dict(panel=panel,D=j,n=len(z),positive=int(z.y.sum()),recall=a.y.sum()/z.y.sum(),fpr=(~a.y).sum()/(~z.y).sum(),
            alerts=len(a),groups=len(b),episodes=len(truth),visible=a.loc[a.y,'eid'].nunique(),leaders=b.loc[b.y,'eid'].nunique())
        for p in [3,7,8,9,13]:
            r['P'+str(p)]=evaluate(batches,truth,p,.1,5)['hit']
        assert max(r['P'+str(p)] for p in [3,7,8,9])<=r['P13']<=r['leaders']<=r['visible']<=len(truth)
        print(r,flush=True);rows.append(r)
    return rows
if __name__=='__main__':
    with threadpool_limits(1):
        rows=[]
        for panel in ['Portmap','UDPLag','sample']:
            rows+=execute(panel)
            pd.DataFrame(rows).to_csv(out/'detection12.csv',index=False)
