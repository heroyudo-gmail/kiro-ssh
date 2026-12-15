from real import original
from queue10 import *
if __name__=='__main__':
    args=original()
    rows=[]
    for k in [25,50,100,250,500,1000]:
        for p in range(4):
            rows.append(replay(*args,p,k))
        print(k,[r['hits'] for r in rows[-4:]],flush=True)
    for w,c in [(60,0),(900,0),(300,.1),(300,.5),(300,1)]:
        for p in [2,3]:rows.append(replay(*args,p,250,w,c))
    pd.DataFrame(rows).to_csv(out/'stress.csv',index=False)
    a,truth,n=args
    print('rounds',n,'best attack',max(x[2] for x in a if x[3]))
    print('benign ahead',sum(x[2]>.945325 and not x[3] for x in a))
    for i in [0,1,2,3]:
        before=[row for row in a if row[0]<min(x[0] for x in truth.values())]
        print('prior backlog',i,replay(before,truth,min(x[0] for x in truth.values())//300,i,5)['backlog'])
