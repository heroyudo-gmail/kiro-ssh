"""Adaptation of Li et al., CVPR 2024, eq. 3-5, for Paper 9 binary MLP."""
import numpy as np
import p8_followup as p

STEPS=5
ETA=0.01
LAMBDA=0.5


def squared_norms(w,x,y):
    """Per-example squared BCE gradient norms including biases, without materializing Jacobians."""
    a=p.fwd_all(w,x)
    delta=(a[-1].ravel()-y)[:,None]
    norms=np.zeros(len(y))
    for l in (2,1,0):
        # Weight derivative is an outer product; the extra 1 accounts for bias.
        norms+=(np.sum(a[l]**2,axis=1)+1)*np.sum(delta**2,axis=1)
        if l:
            delta=(delta @ w[2*l].T)*(a[l]>0)
    return norms


def select(x,y,local,global_w,n):
    # Personal informative model is only used for ranking current-domain rows.
    v=[w.astype(float) for w in local]
    score=np.zeros(len(y))
    q=(1-LAMBDA)/(2*LAMBDA)
    for step in range(1,STEPS+1):
        # Mean rather than summed BCE for comparability across unequal partition sizes.
        g=p.grads(v,x,y)
        v=[w-ETA*(dw+q*(w-anchor)) for w,dw,anchor in zip(v,g,global_w)]
        score+=squared_norms(v,x,y)/step
    if not np.isfinite(score).all():
        raise ArithmeticError('Non-finite PIM score')
    return np.sort(np.argsort(-score,kind='stable')[:n])


def test_norms():
    rng=np.random.RandomState(42)
    w=[v.astype(float) for v in p.init_w([77,128,64,1],42)]
    x,y=rng.randn(10,77),rng.randint(0,2,10)
    target=[sum(np.sum(dw**2) for dw in p.grads(w,x[j:j+1],y[j:j+1])) for j in range(10)]
    np.testing.assert_allclose(squared_norms(w,x,y),target,rtol=1e-10)
    assert len(set(select(x,y,w,w,4)))==4
