"""NumPy MLP and midpoint integrated gradients of the attack logit."""
import numpy as np
from scipy.special import expit
from threadpoolctl import threadpool_limits
def init(seed):
    rng=np.random.default_rng(seed);w=[]
    for a,b in [(76,128),(128,64),(64,1)]:
        w.extend([(rng.normal(size=(a,b))*np.sqrt(2/a)).astype('f'),np.zeros(b,'f')])
    return w
def forward(w,x):
    a=np.maximum(0,x@w[0]+w[1])
    b=np.maximum(0,a@w[2]+w[3])
    return a,b,b@w[4]+w[5]
def prob(w,x):return expit(forward(w,x)[2][:,0])
def train(weights,x,y,rng):
    # One local epoch, fresh Adam state on each invocation
    w=[v.copy() for v in weights]
    m=[0.]*6;v=[0.]*6
    order=rng.permutation(len(x))
    for t,i in enumerate(range(0,len(x),256),1):
        ix=order[i:i+256];z=x[ix]
        a,b,l=forward(w,z)
        e=(expit(l)-y[ix,None])/np.float32(len(z))
        db=(e@w[4].T)*(b>0)
        da=(db@w[2].T)*(a>0)
        grad=[z.T@da,da.sum(0),a.T@db,db.sum(0),b.T@e,e.sum(0)]
        for j,g in enumerate(grad):
            m[j]=.9*m[j]+.1*g;v[j]=.999*v[j]+.001*g*g
            w[j]-=.001*m[j]/(1-.9**t)/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    return w
def avg(lst):return [np.mean(z,axis=0) for z in zip(*lst)]
def ig(w,x,origin,steps=32):
    delta=x-origin
    # First layer is affine along every interpolation path
    a0=origin@w[0]+w[1];da=delta@w[0]
    a=(a0+(np.arange(steps,dtype='f')[:,None,None]+.5)/steps*da).reshape(-1,128)
    b=np.maximum(a,0)@w[2]+w[3]
    back=(((b>0)*w[4].T)@w[2].T)*(a>0)
    attr=delta*(back.reshape(steps,len(x),128).mean(0)@w[0].T)
    residual=np.abs(attr.sum(1)-forward(w,x)[2][:,0]+forward(w,origin)[2].item())
    return attr,residual
def compare(a,b,k=5,eps=1e-8):
    aa=np.abs(a);bb=np.abs(b)
    na=aa.sum(1);nb=bb.sum(1)
    valid=(na>eps)&(nb>eps)
    dist=.5*np.abs(a[valid]/na[valid,None]-b[valid]/nb[valid,None]).sum(1)
    ix=np.argsort(-aa,axis=1,kind='stable')[:,:k]
    iy=np.argsort(-bb,axis=1,kind='stable')[:,:k]
    hit=(ix[:,:,None]==iy[:,None,:]).any(2)
    n=hit.sum(1)
    rows=np.arange(len(a))[:,None]
    av=a[rows,ix];bv=b[rows,ix]
    use=hit&(abs(av)>eps)&(abs(bv)>eps)
    denom=use.sum(1);sel=(denom>0)&valid
    return dict(distance=np.median(dist) if valid.any() else np.nan,
                tail=np.quantile(dist,.9) if valid.any() else np.nan,
                jaccard=np.mean(n[valid]/(2*k-n[valid])) if valid.any() else np.nan,
                sign=np.mean((((av*bv)>0)&use).sum(1)[sel]/denom[sel]) if sel.any() else np.nan,
                valid=int(valid.sum()),signed=int(sel.sum()))
if __name__=='__main__':
    with threadpool_limits(limits=1):
        w=init(42);x=np.random.default_rng(1).normal(size=(32,76)).astype('f')
        a,r=ig(w,x,np.zeros((1,76),'f'))
        assert r.max()<1e-4 and compare(a,a)['distance']==0
        assert compare(a,-a)['sign']==0
        print('IG checks passed')
