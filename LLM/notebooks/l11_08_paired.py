"""Reanalyse archived predictions only, without API calls."""
from l11_07_audit import HERE,OUT,pd,np
a=pd.read_csv(HERE/'out_l11_01/l11_01_test_flows_seed42.csv.gz').set_index('flow_idx',verify_integrity=True)
def load(k):
    return pd.read_csv(HERE/f'out_l11_03/l11_03_results_{k}.csv.gz').query("triage_zone=='Ambiguous_Triage'").set_index('flow_idx',verify_integrity=True).sort_index()
g,h=map(load,['gemini','dry_run'])
assert g.index.equals(h.index) and len(g)==200
s=1-abs(a.p_xgb-.7)+.5*a[['p_xgb','p_rf','p_mlp']].std(axis=1,ddof=0)
gate=a[s>=s.quantile(.85)]
assert len(gate)==12350 and g.index.isin(gate.index).all()
assert (a.loc[g.index].label==g.true_label).all() and (a.loc[g.index].attack_cat==g.true_attack_cat).all()
assert np.allclose(a.loc[g.index].p_xgb,g.p_xgb)
confidence=g.confidence.fillna(.5)
p=np.where(g.llm_pred==1,confidence,1-confidence)
pred={'XGB':g.pred_xgb_05,'heuristic':h.llm_pred,'hard':g.llm_pred}
for w in [.5,.6]:
    pred[str(w)]=(w*g.p_xgb+(1-w)*p>=.5).astype(int)
unseen=gate[~gate.attack_cat.isin(g.true_attack_cat)]
assert len(unseen)==3
fixed=a[~a.index.isin(gate.index)|a.index.isin(unseen.index)]
def cm(y,z):
    return np.bincount(2*np.array(y,dtype=int)+np.array(z,dtype=int),minlength=4)
def mcc(c):
    tn,fp,fn,tp=c.T.astype(float)
    den=np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))
    return np.divide(tp*tn-fp*fn,den,out=np.zeros_like(den),where=den!=0)
rng=np.random.default_rng(2026)
B=5000
rows=[]
for level in ['sample','projected']:
    base=np.zeros(4) if level=='sample' else cm(fixed.label,fixed.pred_xgb_05)
    sums={k:np.tile(base.astype(float),(B+1,1)) for k in pred}
    for cat,sub in g.groupby('true_attack_cat'):
        n=len(sub)
        weight=1 if level=='sample' else (gate.attack_cat==cat).sum()/n
        reps=np.vstack([np.ones(n),rng.multinomial(n,np.full(n,1/n),size=B)])
        for k,z in pred.items():
            c=2*sub.true_label.to_numpy()+z.loc[sub.index].astype(int).to_numpy()
            sums[k]+=weight*(reps@np.eye(4)[c])
    if level=='projected':
        heur=(gate.p_xgb*.5+gate.p_rf*.3+gate.p_mlp*.2>=.58).astype(int)
        assert (heur.loc[h.index]==h.llm_pred).all()
        sums['XGB'][:]=cm(a.label,a.pred_xgb_05)
        sums['heuristic'][:]=base+cm(gate.loc[heur.index.difference(unseen.index)].label,heur.loc[heur.index.difference(unseen.index)])
    for k,c in sums.items():
        m=mcc(c)
        delta=m-mcc(sums['heuristic'])
        low,high=np.quantile(delta[1:],[.025,.975])
        rows.append(dict(level=level,method=k,mcc=m[0],fp=c[0,1],fn=c[0,2],vs_heuristic=delta[0],low=low,high=high,**{f'J{r}':c[0,1]+r*c[0,2] for r in [1,5,10,20]}))
d=pd.DataFrame(rows)
d.to_csv(OUT/'paired.csv',index=False)
print(d.round(4).to_string(index=False))
pd.concat([gate.attack_cat.value_counts(),g.true_attack_cat.value_counts()],axis=1,keys=['gate','sample']).fillna(0).to_csv(OUT/'strata.csv')
