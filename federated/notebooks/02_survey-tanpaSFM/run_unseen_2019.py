"""Evaluate 3-client trained models (CIC2017, CIC2018, UNSW) on unseen 4th client CIC-DDoS2019."""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import matthews_corrcoef, roc_auc_score

sys.path.insert(0, os.path.dirname(__file__))
import run_jJ_fast as base

CACHE = r"d:\coding\kiro-ssh\federated\_s3_unseen"
OUT_DIR = r"d:\coding\kiro-ssh\federated\_jJ_out\unseen_2019"
os.makedirs(OUT_DIR, exist_ok=True)


def load_3clients_and_2019():
    def load_npz(p):
        return np.load(p, allow_pickle=True)

    def load_client(root, c):
        tr = load_npz(os.path.join(CACHE, root, "data", c, f"{c}_train.npz"))
        te = load_npz(os.path.join(CACHE, root, "data", c, f"{c}_test.npz"))
        return dict(
            Xtr=np.asarray(tr["X"], np.float32), ytr=np.asarray(tr["y"], int),
            Xte=np.asarray(te["X"], np.float32), yte=np.asarray(te["y"], int),
            feats=[base.norm_col(f) for f in tr["feats"]],
        )

    RAW = {
        "cic2017": load_client("neardomain", "cic2017"),
        "cic2018": load_client("neardomain", "cic2018"),
        "unsw": load_client("unsw_far", "unsw"),
    }
    f76 = [f for f in RAW["cic2017"]["feats"] if f in set(RAW["cic2018"]["feats"])]
    ext = [f for f in f76 if f not in set(base.NINE)]
    d_ext = len(ext)
    for c in base.NODES:
        idx_map = {f: i for i, f in enumerate(RAW[c]["feats"])}
        cols = [idx_map[k] for k in base.ALIGN_KEYS] if c == "unsw" else [idx_map[f] for f in base.NINE + ext]
        RAW[c]["Xtr"], RAW[c]["ytr"] = base.cap_rows(RAW[c]["Xtr"][:, cols], RAW[c]["ytr"], base.MAX_TRAIN)
        RAW[c]["Xte"], RAW[c]["yte"] = base.cap_rows(RAW[c]["Xte"][:, cols], RAW[c]["yte"], base.MAX_TEST)

    NORMED, NY = {}, {}
    for c in base.NODES:
        Xtr, ytr, Xva, yva, Xte, yte = base.clean_client(RAW[c]["Xtr"], RAW[c]["ytr"], RAW[c]["Xte"], RAW[c]["yte"], seed=0)
        Xtr_n, Xva_n, Xte_n = base.prep_norm(Xtr, Xva, Xte)
        NORMED[c] = dict(tr=Xtr_n, va=Xva_n, te=Xte_n)
        NY[c] = dict(tr=ytr, va=yva, te=yte)

    # Load & deduplicate unseen CIC-DDoS2019 test set (unlabeled site normalization)
    d19 = load_npz(os.path.join(CACHE, "cic2019", "cic2019_test.npz"))
    f19 = [base.norm_col(f) for f in d19["feats"]]
    idx19 = {f: i for i, f in enumerate(f19)}
    cols19 = [idx19[f] for f in base.NINE + ext]
    X19 = np.asarray(d19["X"], np.float32)[:, cols19]
    y19 = np.asarray(d19["y"], int)
    h19 = np.array([hash(r.tobytes()) for r in X19], dtype=np.int64)
    _, keep19 = np.unique(h19, return_index=True)
    keep19 = np.sort(keep19)
    X19, y19 = X19[keep19], y19[keep19]
    slog19 = np.sign(X19) * np.log1p(np.abs(X19))
    mu19 = slog19.mean(0)
    sd19 = slog19.std(0)
    sd19[sd19 == 0] = 1.0
    X19_n = ((slog19 - mu19) / sd19).astype(np.float32)
    print(f"Unseen CIC-DDoS2019 clean test: {X19_n.shape}, attack_rate={y19.mean():.4f}")
    return NORMED, NY, X19_n, y19, d_ext


def run_job(args):
    track, seed, NORMED, NY, X19_n, y19, d_ext = args
    t0 = time.time()
    VF = {c: {sp: base.make_view(track, c, NORMED[c][sp], d_ext) for sp in ("tr", "va")} for c in base.NODES}
    V19 = base.make_view(track, "cic2017", X19_n, d_ext)  # CICFlowMeter client (indicator=1 in F76P)
    d = VF[base.NODES[0]]["tr"].shape[1]
    layers = [d] + base.HID + [1]
    rows = []

    def eval_unseen(method, W, m_owner=None):
        X_eval = base.make_view(track, "cic2017", X19_n, d_ext, m=m_owner) if m_owner else V19
        p = base.predict_big(W, X_eval)
        tp, fp, tn, fn = base.cnt(y19, p)
        mcc = base.mcc_c(tp, fp, tn, fn)
        auc = float(roc_auc_score(y19, p))
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        # Also record 3-client pooled validation MCC for FedProx/Local-best selection
        vtot = np.zeros(4)
        for c in base.NODES:
            Xc = base.make_view(track, c, NORMED[c]["va"], d_ext, m=m_owner) if m_owner else VF[c]["va"]
            pc = base.predict_big(W, Xc)
            vtot += np.array(base.cnt(NY[c]["va"], pc))
        rows.append(dict(track=track, method=method, seed=seed, val3_mcc=base.mcc_c(*vtot),
                         mcc=mcc, auc=auc, recall=rec, fpr=fpr, tp=tp, fp=fp, tn=tn, fn=fn))

    for m in base.NODES:
        rng = np.random.RandomState(seed)
        W = base.local_train(base.init_w(layers, seed), VF[m]["tr"], NY[m]["tr"], base.LOCAL_ONLY_EPOCHS, rng)
        eval_unseen(f"Local-{m}", W, m_owner=m)

    wa = np.array([len(NY[c]["tr"]) for c in base.NODES], dtype=np.float32)
    wa /= wa.sum()

    for mu, mname in [(0.0, "FedAvg")] + [(mu, f"FedProx-{mu}") for mu in base.MUS]:
        rng = np.random.RandomState(seed)
        Wg = base.init_w(layers, seed)
        for _ in range(base.ROUNDS):
            Ws = [base.local_train(Wg, VF[c]["tr"], NY[c]["tr"], base.LOCAL_EPOCHS, rng, mu=mu, Wg=Wg) for c in base.NODES]
            Wg = [sum(w * W[k] for w, W in zip(wa, Ws)) for k in range(len(Ws[0]))]
        eval_unseen(mname, Wg)

    rng = np.random.RandomState(seed)
    Xc = np.vstack([VF[c]["tr"] for c in base.NODES])
    yc = np.concatenate([NY[c]["tr"] for c in base.NODES])
    Wz = base.local_train(base.init_w(layers, seed), Xc, yc, base.CENTRAL_EPOCHS, rng)
    eval_unseen("Central", Wz)
    return track, seed, rows, time.time() - t0


def main():
    t0 = time.time()
    NORMED, NY, X19_n, y19, d_ext = load_3clients_and_2019()
    jobs = [(tr, sd, NORMED, NY, X19_n, y19, d_ext) for tr in ("F9", "F76P") for sd in base.SEEDS]
    all_rows = []
    with ProcessPoolExecutor(max_workers=10) as ex:
        for fut in as_completed([ex.submit(run_job, j) for j in jobs]):
            tr, sd, rows, sec = fut.result()
            all_rows.extend(rows)
            print(f"  done {tr}/seed={sd} in {sec:.1f}s")
    df = pd.DataFrame(all_rows)
    df.to_csv(os.path.join(OUT_DIR, "unseen_2019_per_seed.csv"), index=False)

    # Select FedProx* and Local-best by 3-client pooled val MCC
    extra = []
    for tr, g in df.groupby("track"):
        pvm = g.groupby("method").val3_mcc.mean()
        best_mu = max([m for m in g.method.unique() if m.startswith("FedProx-")], key=lambda m: pvm[m])
        best_loc = max([f"Local-{c}" for c in base.NODES], key=lambda m: pvm[m])
        print(f"{tr}: selected {best_mu} and {best_loc}")
        e1 = g[g.method == best_mu].copy(); e1["method"] = "FedProx*"
        e2 = g[g.method == best_loc].copy(); e2["method"] = "Local-best"
        extra.extend([e1, e2])
    dfx = pd.concat([df] + extra, ignore_index=True)

    def ci(s):
        a = s.values
        m = a.mean()
        h = stats.t.ppf(0.975, len(a) - 1) * a.std(ddof=1) / np.sqrt(len(a))
        return f"{m:.3f} ± {h:.3f}"

    print("\n=== UNSEEN CIC-DDoS2019 SUMMARY (5 seeds) ===")
    for tr in ("F9", "F76P"):
        print(f"\n--- Track {tr} ---")
        sub = dfx[dfx.track == tr]
        for m in ("Local-cic2017", "Local-cic2018", "Local-unsw", "Local-best", "FedAvg", "FedProx*", "Central"):
            g = sub[sub.method == m]
            print(f"{m:14s} | MCC={ci(g.mcc)} | AUC={ci(g.auc)} | Rec={g.recall.mean():.3f} | FPR={g.fpr.mean():.3f}")
    print(f"\nFinished in {(time.time()-t0)/60:.2f} min")


if __name__ == "__main__":
    main()
