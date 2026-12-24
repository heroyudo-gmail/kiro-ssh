"""Build initial and additional panels from raw files with fixed feature order."""
from pathlib import Path
import pandas as pd
import numpy as np
import json,zipfile
HERE=Path(__file__).resolve().parents[2]/'notebook5'
ROOT=HERE.parents[1]
OUT=HERE.parent/'out_p5'/'revision'
CACHE=HERE.parent/'notebook_xai'/'local_data'
def prepare(cache=CACHE):
    OUT.mkdir(parents=True,exist_ok=True);cache.mkdir(parents=True,exist_ok=True)
    schema=json.loads((HERE/'p5_schema.json').read_text('utf8'))
    aliases=schema['aliases']
    def norm(s):
        s=' '.join(s.replace('\ufeff','').lower().split())
        return aliases.get(s,s)
    archive=zipfile.ZipFile(CACHE/'MachineLearningCSV.zip')
    files=[('17test' if 'friday' in f.lower() else '17train',f) for f in sorted(archive.namelist()) if f.lower().endswith('.csv') and not f.startswith('__')]
    files+=[('18test' if day==16 else '18train',next((ROOT/'CICDDoS2018/data').glob(f'*-{day}-02-2018_*csv'))) for day in [14,15,16]]
    files+=[('19test',ROOT/'CICDDoS2019/data/CIC-DDoS2019-Dataset/03-11'/f) for f in ['Portmap.csv','UDPLag.csv']]
    for day in ['21-02','02-03']:
        files.append(('extra'+day[:2],next((ROOT/'CICDDoS2018/data').glob(f'*-{day}-2018_*csv'))))
    def opened(f):return archive.open(f) if isinstance(f,str) else f.open('rb')
    headers=[]
    for tag,f in files:
        with opened(f) as z:headers.append([norm(c) for c in pd.read_csv(z,nrows=0,encoding='latin1').columns])
    features=schema['features']
    assert len(features)>=70 and all(set(features)<=set(h) for h in headers[-2:]),[len(features),set(features)-set(headers[-1])]
    print(len(features),flush=True)
    (OUT/'schema.json').write_text(json.dumps(features,indent=2))
    rng=np.random.default_rng(2404);panels={};manifest=[]
    for (tag,f),cols in zip(files,headers):
        idx=[cols.index(c) for c in features+['label']]
        if "timestamp" in cols:idx.append(cols.index("timestamp"))
        samples=[];n=0
        with opened(f) as z:
            for frame in pd.read_csv(z,usecols=idx,encoding='latin1',chunksize=40000,low_memory=False):
                n+=len(frame)
                frame.columns=[norm(c) for c in frame.columns]
                lab=frame.label.str.strip().str.lower()
                ok=lab.notna() & ~lab.isin(['label',''])
                fam=lab[ok]
                ts=frame.loc[ok,'timestamp'] if 'timestamp' in frame else ''
                frame=frame.loc[ok,features].apply(pd.to_numeric,errors='coerce').astype('float32')
                frame=frame.replace([np.inf,-np.inf],np.nan)
                frame['y']=(lab[ok]!='benign').astype(int)
                frame['family']=fam
                frame['stamp']=ts
                frame['day']=Path(f).name.split('-')[0] if tag.startswith('17') else Path(f).name[:20]
                frame['priority']=rng.random(len(frame))
                samples.append(frame)
                if len(samples)>3:samples=[pd.concat(samples).nsmallest(60000,'priority')]
        part=pd.concat(samples).nsmallest(60000,'priority')
        panels.setdefault(tag,[]).append(part)
        manifest.append([tag,str(Path(f).name),n,len(part),int(part.y.sum())])
        print(manifest[-1],flush=True)
    pd.DataFrame(manifest,columns=['split','file','raw','sample','attack']).to_csv(OUT/'files.csv',index=False)
    seen=set();audit=[]
    for tag in ['17train','18train','17test','18test','19test','extra21','extra02']:
        a=pd.concat(panels.pop(tag)).sort_values('priority')
        ids=pd.util.hash_pandas_object(a[features],index=False)
        a=a.assign(id=ids).drop_duplicates('id')
        before=len(a)
        a=a[~a.id.isin(seen)]
        removed=before-len(a)
        a=a.iloc[:50000 if tag.endswith('train') else 20000]
        assert not a.id.isin(seen).any()
        seen.update(a.id)
        audit.append([tag,before,removed,len(a),int(a.y.sum()),int(a[features].isna().sum().sum())])
        path=(OUT if tag.startswith('extra') else cache)/(tag+'.npz')
        if not path.exists():
            with path.open('xb') as sink:
                np.savez_compressed(sink,x=a[features].to_numpy(),y=a.y.to_numpy(),ids=a.id.to_numpy())
        with np.load(path) as orig:
            assert np.array_equal(a.id,orig['ids']) and np.array_equal(a.y,orig['y']),tag
            np.testing.assert_array_equal(a[features].to_numpy(),orig['x'])
        a[['id','family','stamp','day']].to_csv(OUT/(tag+'.csv'),index=False)
    pd.DataFrame(audit,columns=['split','unique','overlap_removed','n','attack','missing']).to_csv(OUT/'audit.csv',index=False)
    print(audit)
if __name__=='__main__':prepare()
