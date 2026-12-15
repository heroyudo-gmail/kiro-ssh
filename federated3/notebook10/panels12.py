from external import *
import sys
def chunks(path):
    for a in pd.read_csv(path,usecols=[2,4,5,6,7,8,9,10,11,12,13,17,87],chunksize=100000,encoding='latin1',low_memory=False):
        assert a.columns[-1].strip()=='Label' and a.columns[11].strip()=='Bwd Packet Length Max'
        a.columns=['peer','asset','port','Protocol','ts']+features[1:]+['family']
        yield a
def clean(z):
    z=z.copy()
    t=pd.to_datetime(z.ts,format='mixed',errors='coerce')
    z['start']=(t-t.dt.normalize()).dt.total_seconds()
    for col in features+['port']:z[col]=pd.to_numeric(z[col],errors='coerce')
    z=z.dropna().copy()
    z['at']=z.start+z['Flow Duration'].clip(lower=0)/1e6
    z['y']=z.family.str.strip().str.upper().ne('BENIGN')
    for col in ['asset','peer']:z[col]=pd.util.hash_pandas_object(z[col],index=False).values
    return z.drop(columns='ts')
if __name__=='__main__':
    if 'dev' in sys.argv:
        for name in ['DrDoS_NTP','UDPLag','Syn']:
            path=src.parent/'01-12'/(name+'.csv')
            parts=[]
            for a in chunks(path):
                z=clean(a)
                z=z[z['at']<43200] if name=='DrDoS_NTP' else z[z.start>=46800]
                parts.append(z[features+['y','start','at']])
            v=pd.concat(parts,ignore_index=True)
            print(name,len(v),v.y.sum(),v.start.min(),v['at'].max(),flush=True)
            v.to_pickle(out/(name+'_dev.pkl'))
    else:
        parts=[]
        for j,path in enumerate(sorted(src.glob('*.csv'))):
            rng=np.random.default_rng(100+j);z=None;whole=[]
            for a in chunks(path):
                if path.stem in ['Portmap','UDPLag']:whole.append(clean(a))
                a['u']=rng.random(len(a))
                z=pd.concat([z,a],ignore_index=True).nsmallest(100000,'u')
            if whole:pd.concat(whole,ignore_index=True).to_pickle(out/(path.stem+'_full.pkl'))
            parts.append(clean(z)[features+['y','start']])
            print(path.stem,flush=True)
        v=pd.concat(parts,ignore_index=True)
        base=pd.read_pickle(out/'external.pkl')
        assert v.y.equals(base.y) and v.start.equals(base.start)
        v[features].to_pickle(out/'aligned.pkl')
