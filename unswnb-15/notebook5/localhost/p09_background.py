"""Exact empirical interventional Shapley values for small, fully imputed XGB trees."""
from p08_controls import *
from math import factorial

def explain(model,obs,ref):
    # Split each leaf indicator into a product over distinct features. For
    # each (observation,reference) pair, a features must be present and b
    # absent. The marginal coefficient is the corresponding permutation probability.
    assert np.isfinite(obs).all() and np.isfinite(ref).all()
    data_all=np.vstack([obs,ref])
    n=len(obs)
    out=np.zeros_like(obs,dtype=float)
    pos=np.zeros((6,6))
    for i in range(1,6):
        for j in range(6-i):
            pos[i,j]=factorial(i-1)*factorial(j)/factorial(i+j)
    def visit(node,path):
        if 'leaf' not in node:
            col=int(node['split'][1:])
            left=data_all[:,col]<np.float32(node['split_condition'])
            for child in node['children']:
                ok=left if child['nodeid']==node['yes'] else ~left
                visit(child,{**path,col:path.get(col,True)&ok})
            return
        if not path:return
        valid=np.stack(list(path.values()))
        if not valid.any(axis=1).all():return
        x,z=valid[:,:n,None],valid[:,None,n:]
        allowed=(x|z).all(0)
        if not allowed.any():return
        plus,minus=x&~z,z&~x
        a,b=plus.sum(0),minus.sum(0)
        out[:,list(path)]+=node['leaf']*((plus*(allowed*pos[a,b])-minus*(allowed*pos[b,a])).mean(2).T)
    for tree in model.get_booster().get_dump(dump_format='json'):
        visit(json.loads(tree),{})
    margin=model.predict(data_all,output_margin=True)
    bias=margin[n:].mean()
    assert np.allclose(out.sum(1)+bias,margin[:n],atol=3e-5,rtol=0)
    return out,bias

if __name__=='__main__':
    rows=[]
    for src in [17,18]:
        test,t,ids=data(str(35-src)+'test')
        for seed in SEEDS:
            print(src,seed,flush=True)
            ms,x,y=models(src,seed)
            rng=np.random.default_rng(seed+100)
            ref=x[rng.choice(len(x),100,False)]
            hold=use(test,ms['B0'][1])
            p,q=[prob(ms[k][0],hold)>=.5 for k in ['B0','B3']]
            indices=[];groups=[]
            for before in (0,1):
                for after in (0,1):
                    ii=np.flatnonzero((t==1)&(p==before)&(q==after))
                    sample=rng.choice(ii,min(16,len(ii)),False)
                    indices.extend(sample)
                    groups.extend([str(before)+str(after)]*len(sample))
            obs=hold[indices]
            for k in ['B0','B3']:
                model=ms[k][0]
                a,b=explain(model,obs,ref)
                c,d=phi(model,obs)
                for g in sorted(set(groups)):
                    mask=np.array(groups)==g
                    for j,name in enumerate(names):
                        rows.append(dict(src=src,seed=seed,k=k,group=g,n=mask.sum(),feature=name,
                            common=a[mask,j].mean(),path=c[mask,j].mean(),common_base=b,path_base=d.mean()))
            pd.DataFrame(rows).to_csv(OUT.parent/'paper5_results'/'background.csv',index=False)
