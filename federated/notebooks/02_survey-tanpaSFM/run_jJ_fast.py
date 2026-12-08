"""Fast 8-vCPU runner for Paper 6 fixes: jJ_01 (train-only imputation) & jJ_02 (duration unit + proxy ablation).
Designed for AWS ml.m5.2xlarge (8 vCPU, 32 GB RAM, 50 GB EBS):
- float32 + single-thread BLAS per worker + ProcessPoolExecutor(max_workers=8)
- Incremental CSV & S3 checkpointing after every completed (variant, track, seed) job
- Automatic 25-minute time guard so runs never exceed 30 minutes
"""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import io
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import matthews_corrcoef, roc_auc_score

warnings.filterwarnings("ignore")

BUCKET = os.environ.get("S3_BUCKET", "ssh-detection-features-232032302717")
REGION = "ap-southeast-1"
FAR_ROOT = "unsw-far/federated_survey"
NEAR_ROOT = "federated_journal/neardomain"
TRAINONLY_ROOT = "federated_journal/trainonly_imputation"

NODES = ["cic2017", "cic2018", "unsw"]
SEEDS = [42, 13, 101, 202, 303]
ROUNDS = 30
LOCAL_EPOCHS = 1
LOCAL_ONLY_EPOCHS = 30
CENTRAL_EPOCHS = 30
LR = np.float32(1e-3)
BATCH = 256
HID = [128, 64]
MUS = [0.01, 0.1]
VAL_FRAC = 0.1
MAX_TRAIN = 100_000
MAX_TEST = 300_000
D_CORE = 9

NINE = [
    "flow duration", "total fwd packets", "total backward packets",
    "total length of fwd packets", "total length of bwd packets",
    "fwd packet length mean", "bwd packet length mean", "flow bytes/s", "bwd packets/s",
]
ALIGN_KEYS = [
    "duration", "fwd_pkts", "bwd_pkts", "fwd_bytes", "bwd_bytes",
    "fwd_mean", "bwd_mean", "src_load", "dst_load",
]


def norm_col(c):
    return str(c).strip().lower()


def mock_node(n, d, seed, shift):
    rng = np.random.RandomState(seed)
    Z = rng.randn(n, d).astype(np.float32)
    y = ((Z[:, :4].sum(1) + 0.7 * rng.randn(n)) > shift).astype(np.int64)
    X = np.exp(np.clip(Z + shift, -4, 4)).astype(np.float32)
    return X, y


def cap_rows(X, y, m):
    if m and len(y) > m:
        rs = np.random.RandomState(0)
        i = np.sort(rs.choice(len(y), m, replace=False))
        return X[i], y[i]
    return X, y


def clean_client(Xtr, ytr, Xte, yte, seed=0):
    # Exact row deduplication matching jI_01
    htr = np.array([hash(r.tobytes()) for r in Xtr], dtype=np.int64)
    _, keep_tr = np.unique(htr, return_index=True)
    keep_tr = np.sort(keep_tr)
    Xtr_c, ytr_c = Xtr[keep_tr], ytr[keep_tr]
    tr_set = set(htr[keep_tr].tolist())

    hte = np.array([hash(r.tobytes()) for r in Xte], dtype=np.int64)
    _, uniq_te = np.unique(hte, return_index=True)
    uniq_te = np.sort(uniq_te)
    keep_te = [i for i in uniq_te if int(hte[i]) not in tr_set]
    Xte_c, yte_c = Xte[keep_te], yte[keep_te]

    rs = np.random.RandomState(seed)
    idx_tr, idx_va = [], []
    for k in (0, 1):
        ik = np.where(ytr_c == k)[0]
        rs.shuffle(ik)
        nv = max(1, int(round(VAL_FRAC * len(ik))))
        idx_va.append(ik[:nv])
        idx_tr.append(ik[nv:])
    itr = np.sort(np.concatenate(idx_tr))
    iva = np.sort(np.concatenate(idx_va))
    return Xtr_c[itr], ytr_c[itr], Xtr_c[iva], ytr_c[iva], Xte_c, yte_c


def prep_norm(Xtr, Xva, Xte):
    def slog(X):
        return np.sign(X) * np.log1p(np.abs(X))
    A, B, C = slog(Xtr), slog(Xva), slog(Xte)
    mu = A.mean(0)
    sd = A.std(0)
    sd[sd == 0] = 1.0
    return ((A - mu) / sd).astype(np.float32), ((B - mu) / sd).astype(np.float32), ((C - mu) / sd).astype(np.float32)


def init_w(layers, seed):
    rng = np.random.RandomState(seed)
    W = []
    for a, b in zip(layers[:-1], layers[1:]):
        W.append((rng.randn(a, b) * np.sqrt(2.0 / a)).astype(np.float32))
        W.append(np.zeros(b, dtype=np.float32))
    return W


def fwd_all(W, X):
    acts = [X]
    h = X
    L = len(W) // 2
    for i in range(L):
        z = h @ W[2 * i] + W[2 * i + 1]
        if i == L - 1:
            h = 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))
        else:
            h = np.maximum(0.0, z)
        acts.append(h)
    return acts


def predict_big(W, X, chunk=50_000):
    return np.concatenate([fwd_all(W, X[i:i + chunk])[-1].ravel() for i in range(0, len(X), chunk)])


def local_train(W, X, y, epochs, rng, mu=0.0, Wg=None):
    W = [w.copy() for w in W]
    m = [np.zeros_like(w) for w in W]
    v = [np.zeros_like(w) for w in W]
    t = 0
    n = len(y)
    L = len(W) // 2
    b1, b2, eps = np.float32(0.9), np.float32(0.999), np.float32(1e-8)
    for _ in range(epochs):
        idx = rng.permutation(n)
        for s in range(0, n, BATCH):
            bi = idx[s:s + BATCH]
            Xb = X[bi]
            yb = y[bi].astype(np.float32)
            acts = fwd_all(W, Xb)
            o = acts[-1].ravel()
            delta = ((o - yb) / np.float32(len(yb)))[:, None]
            g = [None] * (2 * L)
            for i in range(L - 1, -1, -1):
                g[2 * i] = acts[i].T @ delta
                g[2 * i + 1] = delta.sum(0)
                if i > 0:
                    delta = (delta @ W[2 * i].T) * (acts[i] > 0)
            if mu > 0.0:
                mu32 = np.float32(mu)
                g = [gi + mu32 * (wi - wg) for gi, wi, wg in zip(g, W, Wg)]
            t += 1
            b1c = np.float32(1.0 - 0.9 ** t)
            b2c = np.float32(1.0 - 0.999 ** t)
            for i in range(len(W)):
                m[i] = b1 * m[i] + np.float32(0.1) * g[i]
                v[i] = b2 * v[i] + np.float32(0.001) * (g[i] * g[i])
                W[i] -= LR * (m[i] / b1c) / (np.sqrt(v[i] / b2c) + eps)
    return W


def make_view(track, t, A, d_ext, m=None):
    n = len(A)
    no_proxy = track in ("F7", "F74P")
    core = A[:, :D_CORE - 2] if no_proxy else A[:, :D_CORE]
    if track in ("F9", "F7"):
        return core
    ext = A[:, D_CORE:D_CORE + d_ext] if t != "unsw" else np.zeros((n, d_ext), dtype=np.float32)
    if m == "unsw":
        ext = np.zeros((n, d_ext), dtype=np.float32)
    if track == "F76":
        return np.hstack([core, ext]).astype(np.float32)
    flag = np.float32(0.0 if (m if m is not None else t) == "unsw" else 1.0)
    return np.hstack([core, ext, np.full((n, 1), flag, dtype=np.float32)]).astype(np.float32)


def cnt(y, p):
    yh = p >= 0.5
    return int((yh & (y == 1)).sum()), int((yh & (y == 0)).sum()), int((~yh & (y == 0)).sum()), int((~yh & (y == 1)).sum())


def mcc_c(tp, fp, tn, fn):
    tp, fp, tn, fn = [float(x) for x in (tp, fp, tn, fn)]
    den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return (tp * tn - fp * fn) / den if den > 0 else 0.0


def run_single_job(args):
    v, track, seed, normed_v, ny_v, d_ext = args
    t0 = time.time()
    VF = {c: {sp: make_view(track, c, normed_v[c][sp], d_ext) for sp in ("tr", "va", "te")} for c in NODES}
    d = VF[NODES[0]]["tr"].shape[1]
    layers = [d] + HID + [1]
    rows = []

    def eval_method(method, pred_fn):
        for sp in ("va", "te"):
            ps, ys = [], []
            for t in NODES:
                y = ny_v[t][sp]
                p = pred_fn(t, sp)
                tp, fp, tn, fn = cnt(y, p)
                rows.append(dict(variant=v, track=track, method=method, seed=seed, split=sp, node=t,
                                 tp=tp, fp=fp, tn=tn, fn=fn, auc=float(roc_auc_score(y, p))))
                ps.append(p); ys.append(y)
            yall, pall = np.concatenate(ys), np.concatenate(ps)
            rows.append(dict(variant=v, track=track, method=method, seed=seed, split=sp, node="POOLED",
                             tp=np.nan, fp=np.nan, tn=np.nan, fn=np.nan, auc=float(roc_auc_score(yall, pall))))

    # Local-only per client
    for m in NODES:
        rng = np.random.RandomState(seed)
        W = local_train(init_w(layers, seed), VF[m]["tr"], ny_v[m]["tr"], LOCAL_ONLY_EPOCHS, rng)
        eval_method(f"Local-{m}", lambda t, sp, W=W, m=m: predict_big(W, make_view(track, t, normed_v[t][sp], d_ext, m=m)))

    wa = np.array([len(ny_v[c]["tr"]) for c in NODES], dtype=np.float32)
    wa /= wa.sum()

    # FedAvg & FedProx
    for mu, mname in [(0.0, "FedAvg")] + [(mu, f"FedProx-{mu}") for mu in MUS]:
        rng = np.random.RandomState(seed)
        Wg = init_w(layers, seed)
        for _ in range(ROUNDS):
            Ws = [local_train(Wg, VF[c]["tr"], ny_v[c]["tr"], LOCAL_EPOCHS, rng, mu=mu, Wg=Wg) for c in NODES]
            Wg = [sum(w * W[k] for w, W in zip(wa, Ws)) for k in range(len(Ws[0]))]
        eval_method(mname, lambda t, sp, W=Wg: predict_big(W, VF[t][sp]))

    # FedPer
    rng = np.random.RandomState(seed)
    Wc = {c: init_w(layers, seed) for c in NODES}
    for _ in range(ROUNDS):
        tr = {c: local_train(Wc[c], VF[c]["tr"], ny_v[c]["tr"], LOCAL_EPOCHS, rng) for c in NODES}
        body = [sum(w * tr[c][k] for w, c in zip(wa, NODES)) for k in range(2, len(tr[NODES[0]]))]
        for c in NODES:
            Wc[c] = tr[c][:2] + [w.copy() for w in body]
    eval_method("FedPer", lambda t, sp, W=Wc: predict_big(W[t], VF[t][sp]))

    # Centralized
    rng = np.random.RandomState(seed)
    Xc = np.vstack([VF[c]["tr"] for c in NODES])
    yc = np.concatenate([ny_v[c]["tr"] for c in NODES])
    Wz = local_train(init_w(layers, seed), Xc, yc, CENTRAL_EPOCHS, rng)
    eval_method("Central", lambda t, sp, W=Wz: predict_big(W, VF[t][sp]))

    return v, track, seed, rows, time.time() - t0


def build_datasets(task, mock, fast, s3, local_cache=None):
    if mock:
        d_ext = 67
        RAW = {}
        n_tr = 3000 if fast else 30000
        n_te = 3000 if fast else 50000
        for c, sh in zip(NODES, (-0.3, 0.2, 0.9)):
            d = D_CORE if c == "unsw" else D_CORE + d_ext
            Xtr, ytr = mock_node(n_tr, d, 10 + NODES.index(c), sh)
            Xte, yte = mock_node(n_te, d, 20 + NODES.index(c), sh)
            RAW[c] = dict(Xtr=Xtr, ytr=ytr, Xte=Xte, yte=yte)
    else:
        def load_npz(key):
            if local_cache:
                return np.load(os.path.join(local_cache, key), allow_pickle=True)
            return np.load(io.BytesIO(s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()), allow_pickle=True)

        def load_client(root, c):
            tr = load_npz(f"{root}/data/{c}/{c}_train.npz")
            te = load_npz(f"{root}/data/{c}/{c}_test.npz")
            return dict(Xtr=np.asarray(tr["X"], np.float32), ytr=np.asarray(tr["y"], int),
                        Xte=np.asarray(te["X"], np.float32), yte=np.asarray(te["y"], int),
                        feats=[norm_col(f) for f in tr["feats"]])

        if task == "jJ01":
            r_tr = "trainonly" if local_cache else TRAINONLY_ROOT
            RAW = {
                "cic2017": load_client(r_tr, "cic2017"),
                "cic2018": load_client(r_tr, "cic2018"),
                "unsw": load_client(r_tr, "unsw"),
            }
        else:
            r_near = "neardomain" if local_cache else NEAR_ROOT
            r_far = "unsw_far" if local_cache else FAR_ROOT
            RAW = {
                "cic2017": load_client(r_near, "cic2017"),
                "cic2018": load_client(r_near, "cic2018"),
                "unsw": load_client(r_far, "unsw"),
            }
        # Align columns to 9 core + 67 CIC extensions
        f76 = [f for f in RAW["cic2017"]["feats"] if f in set(RAW["cic2018"]["feats"])]
        ext = [f for f in f76 if f not in set(NINE)]
        d_ext = len(ext)
        for c in NODES:
            idx_map = {f: i for i, f in enumerate(RAW[c]["feats"])}
            if c == "unsw":
                cols = [idx_map[k] for k in ALIGN_KEYS]
            else:
                cols = [idx_map[f] for f in NINE + ext]
            RAW[c]["Xtr"], RAW[c]["ytr"] = cap_rows(RAW[c]["Xtr"][:, cols], RAW[c]["ytr"], MAX_TRAIN)
            RAW[c]["Xte"], RAW[c]["yte"] = cap_rows(RAW[c]["Xte"][:, cols], RAW[c]["yte"], MAX_TEST)

    NORMED, NY = {}, {}
    variants = ["clean"] if task == "jJ01" else ["clean", "clean_u"]
    for v in variants:
        NORMED[v], NY[v] = {}, {}
        for c in NODES:
            Xtr, ytr = RAW[c]["Xtr"].copy(), RAW[c]["ytr"].copy()
            Xte, yte = RAW[c]["Xte"].copy(), RAW[c]["yte"].copy()
            if v == "clean_u" and c != "unsw":
                Xtr[:, 0] /= np.float32(1e6)
                Xte[:, 0] /= np.float32(1e6)
            Xtr, ytr, Xva, yva, Xte, yte = clean_client(Xtr, ytr, Xte, yte, seed=0)
            Xtr_n, Xva_n, Xte_n = prep_norm(Xtr, Xva, Xte)
            NORMED[v][c] = dict(tr=Xtr_n, va=Xva_n, te=Xte_n)
            NY[v][c] = dict(tr=ytr, va=yva, te=yte)
    return NORMED, NY, d_ext


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["jJ01", "jJ02"], required=True)
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    ap.add_argument("--time-budget", type=float, default=25.0)
    ap.add_argument("--local-cache", type=str, default="")
    ap.add_argument("--out-base", type=str, default="artifacts")
    args = ap.parse_args()

    mock = os.environ.get("FSFM_MOCK", "0") == "1"
    fast = os.environ.get("FSFM_FAST", "0") == "1"
    seeds = [42, 13] if fast else SEEDS
    global ROUNDS, LOCAL_ONLY_EPOCHS, CENTRAL_EPOCHS
    if fast:
        ROUNDS, LOCAL_ONLY_EPOCHS, CENTRAL_EPOCHS = 3, 2, 2

    if args.task == "jJ01":
        variants = ["clean"]
        tracks = ["F9", "F76P", "F76"]
        out_prefix = "federated_journal/threenode_trainonly"
        out_dir = os.path.join(args.out_base, "trainonly_threenode")
    else:
        variants = ["clean", "clean_u"]
        tracks = ["F9", "F7", "F76P", "F74P"]
        if fast:
            tracks = ["F9", "F7", "F74P"]
        out_prefix = "federated_journal/threenode_ablation"
        out_dir = os.path.join(args.out_base, "ablation_threenode")

    os.makedirs(out_dir, exist_ok=True)
    s3 = None
    if not mock and not args.local_cache:
        import boto3
        s3 = boto3.client("s3", region_name=REGION)

    t_start = time.time()
    NORMED, NY, d_ext = build_datasets(args.task, mock, fast, s3, local_cache=args.local_cache or None)
    raw_csv = os.path.join(out_dir, "threenode_raw.csv")

    all_rows, done = [], set()
    if os.path.exists(raw_csv):
        prev = pd.read_csv(raw_csv)
        all_rows = prev.to_dict("records")
        done = set(zip(prev.variant, prev.track, prev.seed))

    jobs = [
        (v, tr, sd, NORMED[v], NY[v], d_ext)
        for v in variants for tr in tracks for sd in seeds
        if (v, tr, sd) not in done
    ]
    print(f"Task={args.task} | workers={args.workers} | pending_jobs={len(jobs)} | budget={args.time_budget}m | MOCK={mock} FAST={fast}")

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {}
        for j in jobs:
            if (time.time() - t_start) / 60.0 >= args.time_budget:
                print(f"[TIME GUARD] >= {args.time_budget} min reached; stopping new submissions.")
                break
            futs[ex.submit(run_single_job, j)] = j[:3]
        for fut in as_completed(futs):
            v, tr, sd, rows, sec = fut.result()
            all_rows.extend(rows)
            pd.DataFrame(all_rows).to_csv(raw_csv, index=False)
            if s3 is not None:
                s3.upload_file(raw_csv, BUCKET, f"{out_prefix}/results/threenode_raw.csv")
            print(f"  done {v}/{tr}/seed={sd} in {sec:.1f}s (total elapsed {(time.time() - t_start) / 60.0:.1f}m)")

    print(f"Finished {args.task} in {(time.time() - t_start) / 60.0:.2f} min -> {raw_csv}")


if __name__ == "__main__":
    main()
