"""Frozen external panel. No label or detector score used in sampling."""
from detector import *
src=root.parent/'CICDDoS2019/data/CIC-DDoS2019-Dataset/03-11'
if __name__=='__main__':
    m,h=joblib.load(out/'detector.joblib')
    assert h==.7
    log=[];frames=[]
    with threadpool_limits(1):
        for j,path in enumerate(sorted(src.glob('*.csv'))):
            rng=np.random.default_rng(100+j);z=None;total=0
            for a in pd.read_csv(path,usecols=[2,4,5,6,7,8,9,10,11,12,13,17,87],chunksize=100000,encoding='latin1',low_memory=False):
                assert a.columns[-1].strip()=='Label' and a.columns[11].strip()=='Bwd Packet Length Max'
                a.columns=['peer','asset','port','Protocol','ts']+features[1:]+['family']
                total+=len(a)
                a['u']=rng.random(len(a))
                z=pd.concat([z,a],ignore_index=True).nsmallest(100000,'u')
            t=pd.to_datetime(z.ts,format='mixed',errors='coerce')
            z['start']=(t-t.dt.normalize()).dt.total_seconds()
            for col in features+['port']:z[col]=pd.to_numeric(z[col],errors='coerce')
            z=z.dropna().copy()
            z['p']=m.predict_proba(z[features])[:,1]
            z['at']=z.start+z['Flow Duration'].clip(lower=0)/1e6
            z['y']=z.family.str.strip().str.upper().ne('BENIGN')
            for col in ['asset','peer']:z[col]=pd.util.hash_pandas_object(z[col],index=False).values
            z['file']=path.stem
            frames.append(z[['file','start','at','asset','peer','port','Protocol','p','family','y']])
            with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
            log.append([path.name,sha,total,len(z)])
            print(path.name,total,len(z),flush=True)
    pd.concat(frames,ignore_index=True).to_pickle(out/'external.pkl')
    pd.DataFrame(log,columns=['file','sha256','raw','sample']).to_csv(out/'external_manifest.csv',index=False)
