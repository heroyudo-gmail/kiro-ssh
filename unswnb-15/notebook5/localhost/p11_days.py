"""Fixed supplementary temporal panels. No updating during evaluation."""
from p08_controls import *
from p01_prepare import ROOT,HERE,ast
from pathlib import Path

def panels():
    source=next(''.join(c['source']) for c in json.loads((HERE.parent/'notebook_xai'/'01_preprocessing.ipynb').read_text('utf8'))['cells'] if 'ALIAS =' in ''.join(c['source']))
    aliases=ast.literal_eval(source.split('ALIAS =',1)[1].split('def norm_colname')[0].strip())
    def norm(c):
        s=' '.join(c.replace('\ufeff','').lower().split())
        return aliases.get(s,s)
    seen=set()
    for tag in ('17train','17test','18train','18test','19test'):
        seen.update(data(tag)[2])
    days={}
    for day in ['21-02','22-02','02-03']:
        path=next((ROOT/'CICDDoS2018/data').glob(f'*-{day}-2018_*csv'))
        rng=np.random.default_rng(2405)
        sample=None
        for frame in pd.read_csv(path,chunksize=40000,encoding='latin1',low_memory=False):
            frame.columns=[norm(c) for c in frame.columns]
            lab=frame.label.str.strip().str.lower()
            ok=lab.notna() & ~lab.isin(['label',''])
            part=frame.loc[ok,list(names)].apply(pd.to_numeric,errors='coerce').astype('float32').replace([np.inf,-np.inf],np.nan)
            part['y']=(lab[ok]!='benign').astype(int)
            part['priority']=rng.random(len(part))
            sample=pd.concat([sample,part]).nsmallest(60000,'priority')
        sample['id']=pd.util.hash_pandas_object(sample[list(names)],index=False)
        a=sample.drop_duplicates('id')
        a=a.loc[~a.id.isin(seen)].head(20000)
        seen.update(a.id)
        print(day,len(a),a.y.sum(),flush=True)
        if a.y.nunique()==2:
            days[day]=(a[list(names)].to_numpy(),a.y.to_numpy())
    return days

if __name__=='__main__':
    days=panels()
    rows=[]
    for seed in SEEDS:
        ms,_,_=models(17,seed)
        for day,(test,y) in days.items():
            for k,(m,med,tau) in ms.items():
                rows.append(dict(day=day,n=len(y),attack=y.sum(),seed=seed,k=k,**score(y,prob(m,use(test,med)),tau)))
        pd.DataFrame(rows).to_csv(OUT.parent/'paper5_results'/'days.csv',index=False)
