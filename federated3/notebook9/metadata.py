from prepare import *
import re
idx=[49,69,73,71,74,72,54,56,55,62,60,61,37,30,28,31,29,27,12,14,13,15,39,33,35,51,53,52,45,16,3,20,18,21,19,17,59,57,58,36,25,23,26,24,22,8,10,9,11,38,32,34,77,75,78,76,68,67,41,40,70,42,43,44,48,47,66,65,64,63,46,5,4,7,6,50]
assert sorted(idx)==[i for i in range(3,79)]
source=ROOT.parent/'CICDDoS2018/data'
names=pd.read_csv(next(source.glob('Friday-02*.csv')),nrows=0).columns
allids=pd.Index(np.concatenate([np.load(OUT/f'K2_{r}.npz')['ids'] for r in ('fit','anchor','test')]))
matches=[]
for file in sorted(source.glob('*TrafficForML*.csv')):
    day=pd.to_datetime(re.search(r'\d\d-\d\d-2018',file.name)[0],format='%d-%m-%Y').date()
    for frame in pd.read_csv(file,usecols=list(names[3:]),chunksize=60000,low_memory=False):
        frame=frame.loc[frame.Label!='Label']
        x=frame[names[idx]].astype(float).to_numpy()
        x[x==0]=0
        ids=pd.util.hash_pandas_object(pd.DataFrame(x),index=False).values
        keep=allids.get_indexer(ids)>=0
        matches.append(pd.DataFrame(dict(id=ids[keep],day=str(day),family=frame.Label.values[keep])).drop_duplicates())
    print(day,sum(map(len,matches)),flush=True)
df=pd.concat(matches).drop_duplicates().drop_duplicates('id',keep=False)
df.to_csv(OUT/'metadata.csv',index=False)
print(df.groupby(['day','family']).size())
