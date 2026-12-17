"""Q1 revision experiments A & D:
1. Expanded continuous policy frontier (fusion scaling lambda + RACE-Fusion margin m)
   and label-free OOD shift-aware abstention guard.
2. Multi-day CSE-CIC-IDS2018 transfer validation (13 attack families) + attack-family breakdown.
All risk checks strictly mirror l13_08_recipient.py without peeking at test labels.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import beta
from scipy.spatial.distance import jensenshannon
from threadpoolctl import threadpool_limits

from l13_07_models import OUT, CACHE, arrays, split
from l13_04_factorial import calibrate, ledger, reports, evaluate, COST, SEEDS, HERE
from l13_08_recipient import action, metric, cell, learn

OUT12 = HERE / "out_l13_12"
CIC_MULTI_PATH = HERE.parent / "data/cic2018/cic2018_test.csv.gz"

LAMBDAS = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
MARGINS = [-0.25, 0.0, 0.25, 0.5, 1.0, 1.5, 2.0]

FAMILY_MAP = {
    "Benign": "Benign",
    "SSH-Bruteforce": "BruteForce",
    "FTP-BruteForce": "BruteForce",
    "DDOS attack-HOIC": "DoS/DDoS",
    "DoS attacks-Hulk": "DoS/DDoS",
    "DoS attacks-GoldenEye": "DoS/DDoS",
    "DoS attacks-SlowHTTPTest": "DoS/DDoS",
    "DoS attacks-Slowloris": "DoS/DDoS",
    "DDOS attack-LOIC-UDP": "DoS/DDoS",
    "Bot": "Bot",
    "Infilteration": "Infiltration/Web",
    "Brute Force -Web": "Infiltration/Web",
    "Brute Force -XSS": "Infiltration/Web",
    "SQL Injection": "Infiltration/Web",
}


def load_cic_multiday(unsw_hashes):
    cols_src = ["Flow Duration", "Tot Fwd Pkts", "Tot Bwd Pkts",
                "TotLen Fwd Pkts", "TotLen Bwd Pkts", "label", "attack_cat"]
    d = pd.read_csv(CIC_MULTI_PATH, usecols=cols_src)
    d = d.rename(columns={
        "Flow Duration": "dur", "Tot Fwd Pkts": "spkts", "Tot Bwd Pkts": "dpkts",
        "TotLen Fwd Pkts": "sbytes", "TotLen Bwd Pkts": "dbytes"
    })
    d = d[d["dur"] >= 0].copy()
    feat_cols = ["dur", "spkts", "dpkts", "sbytes", "dbytes"]
    x = np.rint(d[feat_cols].to_numpy(np.float64)).astype(np.int64)
    ok = (x >= 0).all(axis=1)
    x = x[ok]
    y = d["label"].to_numpy(np.int64)[ok]
    cat = d["attack_cat"].to_numpy()[ok]
    h = pd.util.hash_pandas_object(pd.DataFrame(x), index=False).to_numpy()
    keep = ~np.isin(h, unsw_hashes)
    x, y, h, cat = x[keep], y[keep], h[keep], cat[keep]
    z = np.log1p(x) / np.array([15, 4, 4, 9, 9])
    X = np.column_stack([np.ones(len(x)), z, z ** 2, (x == 0) * 1.0,
                         z[:, 1] - z[:, 2], z[:, 3] - z[:, 4]])
    key = np.minimum(7, np.floor(np.log2(1 + x[:, 1:3]))).astype(int) @ np.array([8, 1])
    key = key * 4 + np.digitize(x[:, 0], [100, 10000, 1000000])
    fam = np.array([FAMILY_MAP.get(str(c), "Other") for c in cat])
    return (X, y, h, key), fam


def score_hist(p, bins=10):
    h, _ = np.histogram(np.clip(p, 0.0, 1.0), bins=bins, range=(0.0, 1.0))
    return (h + 1e-6) / (h.sum() + bins * 1e-6)


def key_hist(k):
    h = np.bincount(k, minlength=256).astype(np.float64)
    return (h + 1e-6) / (h.sum() + 256 * 1e-6)


def run_frontier_and_multiday():
    OUT12.mkdir(exist_ok=True)
    A = arrays("A")
    B = arrays("B")
    C_multi, fam_multi = load_cic_multiday(A[2])
    print(f"Loaded CIC-MultiDay: {len(C_multi[1])} flows after hash dedup. Families:",
          pd.Series(fam_multi).value_counts().to_dict(), flush=True)

    policy_rows = []
    risk_rows = []
    det_rows = []
    fam_rows = []

    policy_names = (
        ["F1"]
        + [f"lam_{l:.2f}" for l in LAMBDAS if l > 0]
        + [f"G_{m:.2f}" for m in MARGINS]
        + ["G_0.00_ood"]
    )

    for seed in SEEDS:
        X, Y, H, K = A
        rng, ids = split(A, seed)
        weights = np.load(CACHE / f"weights{seed}.npz")
        sources, models = [], []
        for j, (_, ca, h_idx, _) in enumerate(ids):
            m_loc = calibrate(X[ca], Y[ca], weights["local"][j])
            m_fed = calibrate(X[ca], Y[ca], weights["fed"][j])
            m_cen = calibrate(X[ca], Y[ca], weights["central"])
            models.append((m_loc, m_fed, m_cen))
            prob = m_loc(X[h_idx])
            sources.append((*ledger(K[h_idx], prob), max(0.05, 1 - 4 * np.mean((prob - Y[h_idx]) ** 2))))

        bounds = {}
        ood_ref = {}  # recipient-level unlabeled validation reference distributions & thresholds

        domains = [("validation", A), ("UNSW", A), ("CIC1d", B), ("CICmulti", C_multi)]
        for dom_idx, (domain, data) in enumerate(domains):
            benefits = {}
            ood_triggered_counts = {}
            for j, c in enumerate(COST):
                aux = np.random.default_rng(100 * seed + j)
                if domain == "validation":
                    i = ids[j][2]
                    distinct, ix = np.unique(H[i], return_inverse=True)
                    fit = (aux.random(len(distinct)) < 0.5)[ix]
                    r = aux
                elif domain == "UNSW":
                    i = ids[j][3]
                    r = rng
                elif domain == "CIC1d":
                    i = rng.choice(len(B[1]), 10000, replace=False)
                    r = rng
                else:
                    i = rng.choice(len(C_multi[1]), 10000, replace=False)
                    r = rng

                x, y, h, k = [a[i] for a in data]
                p, q, t = [m(x) for m in models[j]]
                e, count = reports(k, sources, j, r)
                v, w = e["full"]
                s = (q + v) / (1 + w)
                delays = (np.where(r.random(len(y)) < 0.05, 3.0, 1.0),
                          np.where(r.random(len(y)) < 0.2, 15.0, 5.0))

                if domain == "validation":
                    bounds[j] = learn(q[fit], s[fit], c, y[fit], h[fit])
                    use = ~fit
                else:
                    use = np.ones(len(y), dtype=bool)

                # Detector metrics on CICmulti
                if domain == "CICmulti":
                    for mname, z in [("local", p), ("fed", q), ("central", t)]:
                        det_rows.append(dict(seed=seed, client=j, domain=domain, model=mname, **metric(y, z)))
                    # Attack family breakdown (Benign paired with each attack family)
                    f_sub = fam_multi[i]
                    for fname in ["BruteForce", "DoS/DDoS", "Bot", "Infiltration/Web"]:
                        mask = (f_sub == "Benign") | (f_sub == fname)
                        if mask.sum() < 100 or y[mask].sum() < 20:
                            continue
                        d_m = (delays[0][mask], delays[1][mask])
                        g0_m = np.where(bounds[j][cell(q[mask], s[mask], c)] > 0.0, s[mask], q[mask])
                        sc_map = {"F0": p[mask], "F1": q[mask], "F2": (p[mask] + v[mask]) / (1 + w[mask]),
                                  "F3": s[mask], "G_0.00": g0_m}
                        row_f = dict(seed=seed, client=j, family=fname, n=int(mask.sum()),
                                     attack_rate=float(y[mask].mean()),
                                     auc_fed=float(metric(y[mask], q[mask])["AUC"]))
                        for pname, zp in sc_map.items():
                            row_f[f"loss_{pname}"] = float(evaluate(y[mask], zp, c, d_m)["loss"])
                        fam_rows.append(row_f)

                q_u, s_u, v_u, w_u, k_u, cnt_u = q[use], s[use], v[use], w[use], k[use], count[use]
                p_u = p[use]
                d_u = (delays[0][use], delays[1][use])
                label = y[use]
                ref = action(q_u, c)

                draw = np.random.default_rng(900000 + seed * 10 + j + 1000000 * dom_idx)
                samples = draw.integers(len(label), size=(200, 1000))

                # Unlabeled OOD shift detector calibrated strictly via cross-split validation (fit vs ~fit)
                if domain == "validation":
                    ref_q_hist = score_hist(q[fit])
                    ref_k_hist = key_hist(k[fit])
                    val_jsd_q = np.array([jensenshannon(ref_q_hist, score_hist(q_u[idx])) for idx in samples])
                    val_jsd_k = np.array([jensenshannon(ref_k_hist, key_hist(k_u[idx])) for idx in samples])
                    val_cov = np.array([(cnt_u[idx] > 0).mean() for idx in samples])
                    ood_ref[j] = dict(
                        ref_q_hist=ref_q_hist,
                        ref_k_hist=ref_k_hist,
                        thr_jsd_q=float(np.quantile(val_jsd_q, 0.99) * 1.25),
                        thr_jsd_k=float(np.quantile(val_jsd_k, 0.99) * 1.25),
                        thr_cov=float(np.quantile(val_cov, 0.01) - 0.05),
                    )
                    batch_ood = np.zeros(200, dtype=bool)
                    full_ood = False
                else:
                    oref = ood_ref[j]
                    b_jsd_q = np.array([jensenshannon(oref["ref_q_hist"], score_hist(q_u[idx])) for idx in samples])
                    b_jsd_k = np.array([jensenshannon(oref["ref_k_hist"], key_hist(k_u[idx])) for idx in samples])
                    b_cov = np.array([(cnt_u[idx] > 0).mean() for idx in samples])
                    batch_ood = (b_jsd_q > oref["thr_jsd_q"]) | (b_jsd_k > oref["thr_jsd_k"]) | (b_cov < oref["thr_cov"])
                    full_jsd_q = jensenshannon(oref["ref_q_hist"], score_hist(q_u))
                    full_jsd_k = jensenshannon(oref["ref_k_hist"], key_hist(k_u))
                    full_cov = float((cnt_u > 0).mean())
                    full_ood = (full_jsd_q > oref["thr_jsd_q"]) or (full_jsd_k > oref["thr_jsd_k"]) or (full_cov < oref["thr_cov"])
                ood_triggered_counts[j] = float(batch_ood.mean())

                scores = {"F1": q_u}
                if domain != "validation":
                    scores["F0"] = p_u
                    scores["F2"] = (p_u + v_u) / (1 + w_u)
                for lam in LAMBDAS:
                    if lam > 0:
                        scores[f"lam_{lam:.2f}"] = (q_u + lam * v_u) / (1 + lam * w_u)
                for m_val in MARGINS:
                    scores[f"G_{m_val:.2f}"] = np.where(bounds[j][cell(q_u, s_u, c)] > m_val, s_u, q_u)
                # OOD-guarded G_0.00
                g0_base = scores["G_0.00"]
                scores["G_0.00_ood"] = q_u if full_ood else g0_base

                for pname, z in scores.items():
                    diff = action(z, c) - ref
                    benefit = diff * np.where(label == 1, 4.5, -2 * c * d_u[0])
                    if pname in policy_names:
                        if pname == "G_0.00_ood":
                            # Per-batch OOD abstention
                            base_diff = action(g0_base, c) - ref
                            base_ben = base_diff * np.where(label == 1, 4.5, -2 * c * d_u[0])
                            b_arr = np.where(batch_ood, 0.0, base_ben[samples].sum(1))
                            benefits.setdefault(pname, []).append(b_arr)
                        else:
                            benefits.setdefault(pname, []).append(benefit[samples].sum(1))
                    out = evaluate(label, z, c, d_u)
                    policy_rows.append(dict(
                        seed=seed, domain=domain, client=j, policy=pname,
                        n=len(z), change=1000 * np.mean(diff != 0),
                        gain=1000 * benefit.mean(),
                        ood_rate=ood_triggered_counts[j] if pname == "G_0.00_ood" else 0.0,
                        **out
                    ))

            for pname, a in benefits.items():
                harm = -np.min(a, axis=0)
                for eps in (0, 10, 25, 50):
                    k_v = int((harm > eps).sum())
                    risk_rows.append(dict(
                        seed=seed, domain=domain, policy=pname, eps=eps,
                        violations=k_v,
                        upper=beta.ppf(0.95, k_v + 1, 200 - k_v) if k_v < 200 else 1.0,
                        cvar=float(np.sort(harm)[-10:].mean()),
                        batch_gain=float(np.mean(a))
                    ))
        print(f"Finished seed {seed}", flush=True)

    df_pol = pd.DataFrame(policy_rows)
    df_risk = pd.DataFrame(risk_rows)
    df_det = pd.DataFrame(det_rows)
    df_fam = pd.DataFrame(fam_rows)

    df_pol.to_csv(OUT12 / "frontier_policies.csv", index=False)
    df_risk.to_csv(OUT12 / "frontier_risk.csv", index=False)
    df_det.to_csv(OUT12 / "cicmulti_metrics.csv", index=False)
    df_fam.to_csv(OUT12 / "cicmulti_families.csv", index=False)

    # Summarize expanded frontier selection (without OOD guard vs with OOD guard)
    m = df_pol.groupby(["seed", "domain", "policy"])[["change", "gain", "minutes", "loss", "unresolved", "ood_rate"]].mean().reset_index()
    merged = df_risk.merge(m, on=["seed", "domain", "policy"])

    for tag, exclude_ood in [("expanded_no_ood", True), ("expanded_with_ood", False)]:
        sub = merged[merged.policy != "G_0.00_ood"] if exclude_ood else merged
        valid = sub.query("domain=='validation' and upper<=0.05 and gain>=0").sort_values(
            ["change", "gain", "policy"], ascending=[False, False, True])
        chosen = valid.drop_duplicates(["seed", "eps"])[["seed", "eps", "policy"]]
        final = sub.merge(chosen, on=["seed", "eps", "policy"])
        final.to_csv(OUT12 / f"frozen_{tag}.csv", index=False)
        print(f"\n=== Frozen selection ({tag}) at eps=25 ===")
        f25 = final.query("eps==25").copy()
        f25["active"] = f25.policy != "F1"
        f25["passed"] = f25.upper <= 0.05
        for dom, g in f25.groupby("domain"):
            act_pass = int((g.active & g.passed).sum())
            act_fail = int((g.active & ~g.passed).sum())
            det_only = int((~g.active).sum())
            print(f"  {dom:10s}: change={g.change.mean():.2f}, gain={g.gain.mean():+.2f}, "
                  f"CVaR={g.cvar.mean():.2f}, act_pass={act_pass}, act_fail={act_fail}, det_only={det_only}")

    print("\n=== CIC-MultiDay Detector Metrics ===")
    print(df_det.groupby("model")[["F1", "MCC", "AUC", "AP", "ECE", "Brier"]].mean().round(3))

    print("\n=== CIC-MultiDay Factorial & G_0.00 ===")
    cm = df_pol.query("domain=='CICmulti' and policy in ['F0','F1','F2','F3','G_0.00','G_0.00_ood']")
    print(cm.groupby("policy")[["loss", "gain", "change", "minutes", "ood_rate"]].mean().round(2))

    print("\n=== CIC-MultiDay Attack Family Breakdown ===")
    df_fam["F0_F3"] = df_fam["loss_F0"] - df_fam["loss_F3"]
    df_fam["F1_F3"] = df_fam["loss_F1"] - df_fam["loss_F3"]
    df_fam["F1_G0"] = df_fam["loss_F1"] - df_fam["loss_G_0.00"]
    df_fam["inter"] = (df_fam["loss_F1"] - df_fam["loss_F3"]) - (df_fam["loss_F0"] - df_fam["loss_F2"])
    print(df_fam.groupby("family")[["auc_fed", "loss_F0", "loss_F1", "loss_F3", "loss_G_0.00", "F0_F3", "F1_F3", "F1_G0", "inter"]].mean().round(2))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        run_frontier_and_multiday()
