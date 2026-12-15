from ranking import *
labels=pd.read_csv(out/'labels.csv')
def panel(s):
    x=pd.concat([pd.read_pickle(out/(s+'_'+name+'.json.pkl')) for name in ['aminer','wazuh']],ignore_index=True)
    g=labels[labels.scenario==s].sort_values('start').reset_index(drop=True)
    assert (g.start>=g.end.shift().fillna(0)).all()
    counts=x.sensor.value_counts().to_dict()
    x=x[x.sensor!='fastlog'].sort_values('ts',kind='stable').reset_index(drop=True)
    x['eid']=0
    for i,row in g.iterrows():
        x.loc[(x.ts>=row.start)&(x.ts<row.end),'eid']=i+1
    x['target']=(x.eid>0).astype(float)
    return x,g,counts
if __name__=='__main__':
    order=labels.groupby('scenario').start.min().sort_values().index
    train=[];counts=[];results=[];cal=[]
    for s in order[:4]:
        x,g,h=panel(s)
        counts.append(dict(scenario=s,role='dev',**h))
        train.append(x.groupby(['sensor','rule']).target.agg(['size','sum']))
    pool=pd.concat(train).groupby(level=[0,1]).sum()
    base=pool.groupby(level=0).sum()
    prior=(base['sum']+1)/(base['size']+2)
    pool['p']=(pool['sum']+20*pool.index.get_level_values(0).map(prior).to_numpy())/(pool['size']+20)
    for s in order[4:]:
        x,g,h=panel(s)
        counts.append(dict(scenario=s,role='test',**h))
        x=x.join(pool.p,on=['sensor','rule'])
        x['p']=x.p.fillna(x.sensor.map(prior))
        assert x.p.notna().all()
        start=min(x.ts.min(),g.start.min())//300*300
        x['round']=((x.ts-start)//300).astype(int)
        n=1+int((max(x.ts.max(),g.end.max()+900)-start)//300)
        x['sq']=(x.p-x.target)**2
        for sensor,u in x.groupby('sensor'):
            cal.append([s,sensor,len(u),u.target.mean(),u.p.mean(),u.sq.mean()])
            r=u.groupby('round').sq.agg(['size','sum']).reindex(range(n),fill_value=0).rolling(10,min_periods=1).sum().shift(2).fillna(0)
            x.loc[u.index,'err']=u['round'].map((r['sum']+.5)/(r['size']+2))
        truth={i+1:(z.start-start,1,1) for i,z in g.iterrows()}
        for mode in ['within','across']:
            key=['round','host']+(['sensor'] if mode=='within' else [])
            a=x.groupby(key,sort=False)
            b=x.loc[a.p.idxmax()].copy()
            b['members']=a.size().values
            b['first']=a.ts.min().values-start
            b['shared']=a.sensor.nunique().values>1
            # a group is still open until the decision tick, and only then eligible
            batches=[[] for _ in range(n)]
            for t,at,p,m,e,err in b[['round','first','p','members','eid','err']].itertuples(index=False,name=None):
                batches[t].append((at,p,m,e,1,err,0,0,0))
            for pol in [8,19,13]:
                v=evaluate(batches,truth,pol)
                results.append([s,mode,pol,len(x),len(b),b.shared.sum(),len(g),x.loc[x.eid>0,'eid'].nunique(),v['hit'],v['reviews']])
    a=pd.DataFrame(counts)
    assert a[['AMiner','Wazuh','Suricata','fastlog']].sum().sum()==2655821
    print(a.groupby('role').sum(numeric_only=True))
    a.to_csv(out/'ait_counts.csv',index=False)
    d=pd.DataFrame(results,columns='scenario mode policy alerts groups shared phases visible hit reviews'.split())
    d.to_csv(out/'ait_phase.csv',index=False)
    pd.DataFrame(cal,columns='scenario sensor n rate estimate brier'.split()).to_csv(out/'ait_scores.csv',index=False)
    print(d.groupby(['mode','policy']).sum(numeric_only=True))
    print(d.pivot(index=['scenario','mode'],columns='policy',values='hit'))
