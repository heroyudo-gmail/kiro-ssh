from queue10 import *
def pairs(a):
    groups=Counter();inside=Counter();events=Counter()
    for at,key,p,e,*_ in a:
        if e:
            g=((at+299)//300,key)
            groups[g]+=1;inside[g,e]+=1;events[e]+=1
    def n(c):return sum(x*(x-1)//2 for x in c.values())
    return n(inside)/n(groups),n(inside)/n(events)
if __name__=='__main__':
    rows=[]
    for s in range(30):
        a,b,n=simulate(s)
        prec,rec=pairs(a)
        for p in [3,4,5,6]:
            v=[];z=[]
            replay(a,b,n,p,trace=v,fixed=True)
            replay([r for r in a if r[0]<=15000],b,50,p,trace=z,fixed=True)
            assert z==[r for r in v if r[2]<=50]
        x=simulate(s,True)
        r4=replay(*x,4,fixed=True);r5=replay(*x,5,fixed=True)
        rows.append([s,prec,rec,r4['priority'],r5['priority']])
    q=pd.DataFrame(rows,columns=['seed','pair_precision','pair_recall','hom4','hom5'])
    q.to_csv(out/'checks.csv',index=False)
    print(q.mean())
