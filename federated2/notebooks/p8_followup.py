"""Paper 9 follow-up studies. Local CPU, read-only S3 fallback, no synthetic data."""
from pathlib import Path
import os
import hashlib
import json
import time
import sys
import platform
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'p8_cache'
BUCKET = 'ssh-detection-features-232032302717'
REGION = 'ap-southeast-1'
PHASES = ('unsw','cic2017','cic2018','cic2019')
SEEDS = (42,13,101,202,303)
BATCH, LR, ROUNDS = 1024, 1e-3, 15
FULL = 'FCL-PerCal'
REPLAY = 'FedReplay'
CAL = 'FedReplay+Cal'
CENTRAL = 'Central-Replay+Cal'
AVG = 'FedAvg'
DROP_E = 'FCL-noEWC'
DROP_M = 'FCL-noMix'
DROP_C = 'FCL-noCal'
ZERO = 'FCL-B0'


def fetch(mode):
    if mode not in ('local','sagemaker'):
        raise ValueError(mode)
    CACHE.mkdir(exist_ok=True)
    hashes = {}
    for c in PHASES:
        prefix = {'unsw':'unsw-far/federated_survey/data/unsw',
                  'cic2019':'federated1/data/cic2019'}.get(c,'federated_journal/neardomain/data/'+c)
        for split in ('train','test'):
            path = CACHE / f'{c}_{split}.npz'
            if not path.is_file():
                import boto3
                tmp = path.with_suffix('.partial')
                boto3.client('s3', region_name=REGION).download_file(BUCKET,prefix+'/'+path.name,str(tmp))
                with np.load(tmp,allow_pickle=False) as z:
                    assert {'X','y','feats'} <= set(z.files)
                tmp.replace(path)
            hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def load():
    # Same cap order and RandomState as p8_01.
    rng = np.random.RandomState(0)
    raw = {}
    reference = None
    for c in (*PHASES[1:], 'unsw'):
        parts = []
        for sp,limit in [('train',30000),('test',50000)]:
            with np.load(CACHE / f'{c}_{sp}.npz',allow_pickle=False) as z:
                names = list(map(str,z['feats']))
                X, y = z['X'], z['y'].astype(int).reshape(-1)
            assert X.shape == (len(y),9 if c=='unsw' else 76)
            if len(y)>limit:
                idx=np.sort(rng.choice(len(y),limit,replace=False))
                X,y=X[idx],y[idx]
            if c!='unsw':
                core=[names.index(n) for n in NINE]
                order=core+[i for i in range(76) if i not in core]
                names=[names[i] for i in order]
                if reference is None:
                    reference=names
                assert names==reference
                X=X[:,order]
            assert np.isfinite(X).all() and set(y)=={0,1}
            parts.extend([X.astype(float),y])
        raw[c] = clean_node(*parts)
    return raw


def pick(y, n, rng):
    """Stratified exact-size sampling, preserving both classes when feasible."""
    if n>=len(y):
        return np.arange(len(y))
    pos,neg=np.where(y==1)[0],np.where(y==0)[0]
    k=int(np.clip(round(y.mean()*n),max(1,n-len(neg)),min(n-1,len(pos))))
    return np.sort(np.r_[rng.choice(pos,k,False),rng.choice(neg,n-k,False)])


def split_ids(y, seed, skew):
    rng=np.random.RandomState(seed)
    if not skew:
        return np.array_split(rng.permutation(len(y)),3)
    # Persistent synthetic client identities with opposing class skews.
    ids=[[] for _ in range(3)]
    for cls in (0,1):
        ix=rng.permutation(np.flatnonzero(y==cls))
        cuts=np.rint(np.array([.15,.45] if cls else [.55,.85])*len(ix)).astype(int)
        for i,part in enumerate(np.split(ix,cuts)):
            ids[i].extend(part)
    return [rng.permutation(x) for x in ids]


def prepare(raw, seed, frac, scenario):
    phases=[]
    for j,c in enumerate(PHASES):
        X,y,test,yt=raw[c]
        if j==3 and frac<1:
            ids=pick(y,round(frac*len(y)),np.random.RandomState(seed+888))
            X,y=X[ids],y[ids]
        X,y,val,yv=split_val(X,y,.1)
        shared=scenario=='shared'
        skew=scenario=='local_skew'
        ti=split_ids(y,seed+10*j,skew)
        vi=split_ids(yv,seed+10*j+1,skew)
        ei=split_ids(yt,seed+10*j+2,skew)
        clients=[]
        for k in range(3):
            train=np.arange(len(y)) if shared else ti[k]
            valid=np.arange(len(yv)) if shared else vi[k]
            testid=np.arange(len(yt)) if shared else ei[k]
            A=lsign(X[train])
            mu,sd=A.mean(0),A.std(0)
            sd[sd==0]=1
            def transform(x):
                z=((lsign(x)-mu)/sd).astype('f')
                ret=np.zeros((len(x),77),'f')
                ret[:,:z.shape[1]]=z
                ret[:,-1]=int(c!='unsw')
                return ret
            clients.append(dict(tr=(transform(X[ti[k]]),y[ti[k]]),
                                va=(transform(val[valid]),yv[valid]),
                                te=(transform(test[testid]),yt[testid]),
                                pool=(transform(X),y) if shared and k==0 else None))
        phases.append(clients)
    return phases


# Shared computations adapted from p8_01, including its Fisher approximation.
NINE = ['flow duration', 'total fwd packets', 'total backward packets',
        'total length of fwd packets', 'total length of bwd packets',
        'fwd packet length mean', 'bwd packet length mean', 'flow bytes/s', 'bwd packets/s']
D_CORE = 9

def hrow(X): return pd.util.hash_pandas_object(pd.DataFrame(X), index=False).values
def clean_node(Xtr, ytr, Xte, yte):
    htr = hrow(Xtr); _, i = np.unique(htr, return_index=True); i = np.sort(i)
    hte = hrow(Xte); _, j = np.unique(hte, return_index=True); first = np.zeros(len(hte), bool); first[j] = True
    keep = first & ~np.isin(hte, htr)
    return Xtr[i], ytr[i], Xte[keep], yte[keep]

def split_val(X, y, frac, seed=0):
    rng = np.random.RandomState(seed); va = np.zeros(len(y), bool)
    for k in (0, 1):
        idx = np.where(y == k)[0]
        va[rng.choice(idx, int(round(frac * len(idx))), replace=False)] = True
    return X[~va], y[~va], X[va], y[va]

def lsign(X): return np.sign(X) * np.log1p(np.abs(X))

# ---------------- Mesin MLP & Continual Learning Helpers ----------------
def init_w(layers, seed):
    rng = np.random.RandomState(seed); W = []
    for a, b in zip(layers[:-1], layers[1:]):
        W.append((rng.randn(a, b) * np.sqrt(2.0 / a)).astype(np.float32))
        W.append(np.zeros(b, dtype=np.float32))
    return W

def fwd_all(W, X):
    acts = [X]; h = X; L = len(W) // 2
    for i in range(L):
        z = h @ W[2 * i] + W[2 * i + 1]
        h = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30))) if i == L - 1 else np.maximum(0, z)
        acts.append(h)
    return acts

def predict(W, X): return fwd_all(W, X)[-1].ravel()

def grads(W, Xb, yb, ewc_list=None, W_old=None, lwf_lam=0.0):
    L = len(W) // 2; acts = fwd_all(W, Xb); o = acts[-1].ravel()
    if lwf_lam > 0.0 and W_old is not None:
        o_old = predict(W_old, Xb)
        eff_y = (yb + lwf_lam * o_old) / (1.0 + lwf_lam)
        delta = ((o - eff_y) / len(yb))[:, None]
    else:
        delta = ((o - yb) / len(yb))[:, None]
    g = [None] * (2 * L)
    for i in range(L - 1, -1, -1):
        g[2 * i] = acts[i].T @ delta; g[2 * i + 1] = delta.sum(0)
        if i > 0: delta = (delta @ W[2 * i].T) * (acts[i] > 0)
    if ewc_list:
        for F_old, W_star, lam in ewc_list:
            for i in range(len(W)):
                g[i] = g[i] + lam * F_old[i] * (W[i] - W_star[i])
    return g

def compute_fisher(W, X, y, max_s=2000):
    n = min(len(y), max_s)
    idx = np.arange(n)
    F = [np.zeros_like(w) for w in W]
    for s in range(0, n, 256):
        bi = idx[s:s+256]
        g = grads(W, X[bi], y[bi].astype(float))
        for i in range(len(W)):
            F[i] += g[i] ** 2
    for i in range(len(W)):
        F[i] /= max(1, (n // 256))
    return F

def local_train(W, X, y, epochs, rng, ewc_list=None, W_old=None, lwf_lam=0.0):
    W = [w.copy() for w in W]; m = [np.zeros_like(w) for w in W]; v = [np.zeros_like(w) for w in W]
    t = 0; n = len(y)
    for _ in range(epochs):
        idx = rng.permutation(n)
        for s in range(0, n, BATCH):
            bi = idx[s:s + BATCH]
            g = grads(W, X[bi], y[bi].astype(float), ewc_list=ewc_list, W_old=W_old, lwf_lam=lwf_lam)
            t += 1
            for i in range(len(W)):
                m[i] = 0.9 * m[i] + 0.1 * g[i]; v[i] = 0.999 * v[i] + 0.001 * g[i] ** 2
                W[i] -= LR * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    return W

def conf_counts(y, p, thr=0.5):
    pred = (p >= thr).astype(int)
    tp = int(np.sum((y == 1) & (pred == 1))); tn = int(np.sum((y == 0) & (pred == 0)))
    fp = int(np.sum((y == 0) & (pred == 1))); fn = int(np.sum((y == 1) & (pred == 0)))
    return np.array([tp, tn, fp, fn], dtype=float)

def mcc_from_counts(C):
    tp, tn, fp, fn = C
    den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return float((tp * tn - fp * fn) / den) if den > 0 else 0.0

def best_threshold(y, p):
    # An MCC optimum cannot be estimated from one validation class.
    if len(np.unique(y))<2:
        return .5
    best_t, best_m = 0.5, -1.0
    for t in np.linspace(0.1, 0.9, 33):
        m = mcc_from_counts(conf_counts(y, p, t))
        if m > best_m: best_m, best_t = m, float(t)
    return best_t

def avg_weights(Ws, weights):
    w_tot = sum(weights)
    return [sum((wt / w_tot) * Wk[i] for Wk, wt in zip(Ws, weights)) for i in range(len(Ws[0]))]




def combine(parts):
    return tuple(np.concatenate(xs) for xs in zip(*parts))


def evaluate(W, data, calibrated):
    X,y=data['te']
    tau=best_threshold(data['va'][1],predict(W,data['va'][0])) if calibrated else .5
    counts=conf_counts(y,predict(W,X),tau)
    return dict(threshold=tau,mcc=mcc_from_counts(counts),
                **dict(zip(('tp','tn','fp','fn'),counts.astype(int))))


def simulate(phases, seed, scenario, method, frac):
    shared=scenario=='shared'
    central=method==CENTRAL
    mixing=method in (FULL,DROP_E,ZERO)
    ewc=method in (FULL,DROP_M,ZERO)
    replay=method not in (AVG,ZERO)
    variants={FULL:[FULL,DROP_C],REPLAY:[REPLAY,CAL]}.get(method,[method])
    init=init_w([77,128,64,1],seed)
    models=[init]*3
    memories=[[] for _ in models]
    penalties=[[] for _ in models]
    rows=[]
    for i,clients in enumerate(phases):
        active=[combine([c['tr']]+memories[k]) for k,c in enumerate(clients)]
        if central:
            active=[combine(active)]
        for rd in range(ROUNDS):
            weights=[]
            for k,(x,y) in enumerate(active):
                # Same stream for matched configurations regardless of replay sampling.
                rng=np.random.RandomState(seed+100000*i+100*rd+k)
                weights.append(local_train(models[k],x,y,1,rng,penalties[k]))
            global_w=avg_weights(weights,[len(y) for _,y in active])
            if mixing:
                models=[[.7*w[l]+.3*global_w[l] for l in (0,1)]+global_w[2:] for w in weights]
            else:
                models=[global_w]*3
        if not all(np.isfinite(w).all() for W in models for w in W):
            raise ArithmeticError('Nonfinite model weights')
        for k,W in enumerate(models):
            for j in range(i+1):
                for variant in variants:
                    if shared and not mixing and k:
                        continue  # identical predictions replicated below
                    data=phases[j][k]
                    score=evaluate(W,data,variant not in (AVG,REPLAY,DROP_C))
                    for idx in (range(3) if shared and not mixing else [k]):
                        rows.append(dict(seed=seed,scenario=scenario,fraction=frac,
                                         method=variant,stage=i+1,domain=PHASES[j],client=idx,
                                         validation_n=len(data['va'][1]),**score))
        if i==3:
            break
        for k,c in enumerate(clients):
            x,y=clients[0]['pool'] if shared else c['tr']
            if ewc:
                ref=models[0] if shared else models[k]
                fisher=compute_fisher(ref,x,y)
                fisher[0].fill(0)
                fisher[1].fill(0)
                penalties[k].append((fisher,[w.copy() for w in ref],5.))
            if replay:
                # Local buffers divide a total budget of 500 among three owners.
                count=500 if shared else (167,167,166)[k]
                rng=np.random.RandomState(seed+5000+i*10+(0 if shared else k))
                chosen=pick(y,count,rng)
                memories[k].append((x[chosen],y[chosen]))
    return rows


GROUP=['scenario','fraction','method']


def summarize(frame):
    result=[]
    for keys,g in frame.groupby(GROUP+['seed']):
        mat=g.pivot(index='stage',columns=['domain','client'],values='mcc')
        assert len(g)==30 and g.mcc.between(-1,1).all()
        final=np.array([mat.loc[4,d].to_numpy() for d in PHASES])
        initial=np.array([mat.loc[j+1,d].to_numpy() for j,d in enumerate(PHASES[:3])])
        clients=final.mean(axis=0)
        result.append(dict(zip(GROUP+['seed'],keys),avg_mcc=final.mean(),
                      worst_phase_mcc=final.mean(axis=1).min(),worst_client_mcc=clients.min(),
                      client_sd=clients.std(ddof=1),bwt_mcc=(final[:3]-initial).mean(),
                      new_mcc=final[-1].mean(),retention=final[:3].mean(),
                      client0_mcc=clients[0]))
    return pd.DataFrame(result)


def plan(study):
    if study==4:
        return [('shared',1.,[AVG,REPLAY,DROP_E,DROP_M,FULL,ZERO])]
    if study==5:
        return [(s,1.,[REPLAY,FULL]) for s in ('local_iid','local_skew')]
    if study==6:
        return [('local_iid',f,[CENTRAL,REPLAY,FULL]) for f in (.01,.05,1.)]
    raise ValueError(study)


def run(study, mode='local'):
    from scipy.stats import t
    hashes=fetch(mode)
    folder=ROOT/f'out_p8_{study:02d}'
    folder.mkdir(exist_ok=True)
    metadata=dict(sha256=hashes,code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  seeds=SEEDS,rounds=ROUNDS,mode=mode,python=sys.version,
                  platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__)
    stamp=folder/'manifest.json'
    info=json.dumps(metadata,indent=2)
    # The only numerical change from v1 is the one-class fallback.
    # Studies 4 and 5 have both validation classes in every partition.
    old_code='0072d93333b6f2f7046590a6cc94d31d10013a6bcfad6f68365088cc00a39d18'
    legacy=study in (4,5) and stamp.exists() and stamp.read_text()==info.replace(metadata['code'],old_code)
    if stamp.exists() and stamp.read_text()!=info and not legacy:
        raise RuntimeError(f'Data, code or environment changed. Archive {folder} before restarting.')
    if not legacy:
        stamp.write_text(info)
    raw=load()
    frames=[]
    budgets=[]
    with threadpool_limits(limits=1):
        for scenario,frac,methods in plan(study):
            for seed in SEEDS:
                phases=prepare(raw,seed,frac,scenario)
                if legacy:
                    assert all(len(np.unique(c["va"][1]))==2 for g in phases for c in g)
                for i,g in enumerate(phases):
                    for k,c in enumerate(g):
                        budgets.append(dict(scenario=scenario,fraction=frac,seed=seed,
                                            domain=PHASES[i],client=k,
                                            train=len(c['tr'][1]),positive=int(c['tr'][1].sum()),
                                            validation=len(c['va'][1]),test=len(c['te'][1])))
                for m in methods:
                    target=folder/f'{scenario}_{frac}_{seed}_{m}.csv'
                    if not target.exists():
                        start=time.perf_counter()
                        frame=pd.DataFrame(simulate(phases,seed,scenario,m,frac))
                        tmp=target.with_suffix('.tmp')
                        frame.to_csv(tmp,index=False)
                        tmp.replace(target)
                        print(scenario,frac,seed,m,round(time.perf_counter()-start,2),'s',flush=True)
                    frames.append(pd.read_csv(target))
    all_rows=pd.concat(frames,ignore_index=True)
    scores=summarize(all_rows)
    stats=scores.groupby(GROUP)
    means=stats.mean(numeric_only=True).drop(columns='seed')
    ci=stats[means.columns.tolist()].sem()*t.ppf(.975,len(SEEDS)-1)
    assert (stats.size()==len(SEEDS)).all()
    for name,df in [('matrix',all_rows),('per_seed',scores),('budgets',pd.DataFrame(budgets)),
                    ('summary',means.join(ci.add_suffix('_ci95_half')).reset_index())]:
        df.to_csv(folder/f'p8_{study:02d}_{name}.csv',index=False)
    return means.round(4)
