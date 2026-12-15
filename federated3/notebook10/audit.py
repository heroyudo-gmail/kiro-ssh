from pathlib import Path
import pandas as pd,numpy as np,hashlib
root=Path(__file__).resolve().parents[1]
out=root/'out_p10';out.mkdir(exist_ok=True)
fig=root/'figure-p10';fig.mkdir(exist_ok=True)
data=root.parent/'CICDDoS2018/data'
cols=['Src IP','Dst IP','Dst Port','Protocol','Timestamp','Flow Duration','Tot Fwd Pkts','Tot Bwd Pkts','TotLen Fwd Pkts','TotLen Bwd Pkts','Fwd Pkt Len Max','Bwd Pkt Len Max','Label']
if __name__=='__main__':
    rows=[]
    for f in sorted(data.glob('*TrafficForML*.csv')):
        fields=pd.read_csv(f,nrows=0).columns
        rows.append([f.name,','.join(sorted(set(cols)-set(fields))) or 'ok'])
    pd.DataFrame(rows,columns=['file','missing']).to_csv(out/'audit.csv',index=False)
    f=next(data.glob('Thes*.csv'))
    with f.open('rb') as h:(out/'sha256.txt').write_text(hashlib.file_digest(h,'sha256').hexdigest()+'  '+f.name)
    for i,x in enumerate(pd.read_csv(f,usecols=cols,chunksize=250000,low_memory=False)):
        x=x.loc[x.Label!='Label',cols].copy()
        for k in cols[2:4]+cols[5:-1]:x[k]=pd.to_numeric(x[k],errors='coerce')
        x['Timestamp']=pd.to_datetime(x.Timestamp,format='%d/%m/%Y %H:%M:%S',errors='coerce')
        x=x.dropna()
        for k in cols[:2]:x[k]=pd.util.hash_pandas_object(x[k],index=False).values
        x.to_pickle(out/f'part{i:03}.pkl')
        print(i,len(x),x.Timestamp.min(),x.Timestamp.max(),x.Label.value_counts().to_dict(),flush=True)
    (out/'count.txt').write_text(str(i+1))
