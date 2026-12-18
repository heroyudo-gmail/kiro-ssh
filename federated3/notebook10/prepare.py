from pathlib import Path
import numpy as np,pandas as pd,hashlib,json
from sklearn.model_selection import train_test_split
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT.parent/'federated2/notebooks/p8_cache'
OUT=ROOT/'out_p10'
FIG=ROOT/'figure-p10'
SEEDS=[42,13,101,202,303]
SCEN=['S0','S1','S2K1','S2K2','S2K3']
def prepare():
    OUT.mkdir(exist_ok=True)
    expected={line.split()[1]:line.split()[0] for line in (Path(__file__).parent/'sumber.sha256').read_text().splitlines()}
    dfs=[];sources=[];names=None
    for role in ['train','test']:
        for c,ds in enumerate(['cic2017','cic2018','cic2019'],1):
            path=DATA/f'{ds}_{role}.npz'
            with np.load(path) as z:
                if names is None:names=z['feats'].tolist()
                assert names==z['feats'].tolist()
                x=z['X'];y=z['y']
                assert np.isfinite(x).all() and set(y)=={0,1}
                x[x==0]=0
                ids=pd.util.hash_pandas_object(pd.DataFrame(x),index=False).values
                dfs.append(pd.DataFrame(dict(role=role,c=c,idx=np.arange(len(y)),y=y,id=ids)))
                sources.append([path.name,hashlib.sha256(path.read_bytes()).hexdigest()])
                if sources[-1][1]!=expected[path.name]:raise ValueError('Input hash differs: '+path.name)
    pd.DataFrame(sources,columns=['file','sha256']).to_csv(OUT/'sources.csv',index=False)
    (OUT/'features.json').write_text(json.dumps(names))
    d=pd.concat(dfs,ignore_index=True)
    # Assign eligibility from training labels only. Test conflicts are audited within test.
    audit=[];parts=[]
    train=d[d.role=='train']
    for role,g in d.groupby('role',sort=False):
        conflict=g.groupby('id').y.transform('nunique')>1
        multi=g.groupby('id').c.transform('nunique')>1
        seen=g.id.isin(train.id) if role=='test' else pd.Series(False,index=g.index)
        keep=~(seen|conflict|multi|g.id.duplicated())
        for c in [1,2,3]:
            sel=g.c==c
            v=g.loc[sel&keep].copy()
            audit.append([role,c,sel.sum(),(sel&seen).sum(),(sel&multi).sum(),(sel&conflict).sum(),len(v),v.y.sum()])
            if role=='train':
                f,r=train_test_split(v.index,test_size=.30,random_state=42,stratify=v.y)
                cal,anchor=train_test_split(r,test_size=.5,random_state=42,stratify=v.loc[r].y)
                for k,ix in [('fit',f),('cal',cal),('anchor',anchor)]:v.loc[ix,'part']=k
            else:v['part']='test'
            parts.append(v)
            path=DATA/f'cic{2016+c}_{role}.npz'
            with np.load(path) as z:x=z['X'][v.idx.values]
            for name,h in v.groupby('part'):
                np.savez(OUT/f'K{c}_{name}.npz',x=x[v.index.get_indexer(h.index)],y=h.y.values,ids=h.id.values)
    manifest=pd.concat(parts)
    assert manifest.id.is_unique
    manifest.to_csv(OUT/'manifest.csv',index=False)
    report=pd.DataFrame(audit,columns='role c raw seen other_client conflict retained attacks'.split())
    report.to_csv(OUT/'audit.csv',index=False)
    print(report.to_string(index=False))
    print(manifest.groupby(['part','c','y']).size().unstack())
if __name__=='__main__':prepare()
