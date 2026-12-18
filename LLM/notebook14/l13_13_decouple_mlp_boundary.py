"""Q1 revision experiments B & C:
1. Experiment B (Non-Duration Decoupling Control):
   Partition UNSW-NB15 clients by attack-category affinity (completely decoupled from flow duration),
   then run full F0-F3 factorial, RACE-Fusion (G_0, G_0.5), and Safety Boundary (eps=25) on UNSW & CIC-MultiDay.
2. Experiment C (Nonlinear MLP-FedAvg & MLP-FedProx Safety Boundary):
   Evaluate RACE-Fusion and Collaboration Safety Boundary (eps=25) for MLP-FedAvg and MLP-FedProx
   across 20 seeds on UNSW & CIC-MultiDay.
"""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy.stats import beta
from threadpoolctl import threadpool_limits

from l13_04_factorial import FILES, COST, SEEDS, HERE, train, calibrate, ledger, reports, evaluate
from l13_07_models import arrays, split
from l13_08_recipient import action, cell, learn
from l13_09_nonlinear import train_mlp, logit
from l13_12_frontier_multiday import load_cic_multiday, OUT12

ATTACK_CLUSTER = {
    "Generic": 0,
    "Fuzzers": 0,
    "Exploits": 1,
    "Shellcode": 1,
    "DoS": 2,
    "Worms": 2,
    "Reconnaissance": 3,
    "Analysis": 3,
    "Backdoor": 3,
}


def load_unsw_attack_cat():
    cats = pd.concat(
        [pd.read_csv(f, usecols=["attack_cat"])["attack_cat"] for f in FILES[:2]],
        ignore_index=True,
    ).to_numpy()
    return cats


def split_decoupled(A, cats, seed):
    X, Y, h, K = A
    rng = np.random.default_rng(seed + 77000)
    _, inv = np.unique(h, return_inverse=True)
    stage = rng.choice(4, inv.max() + 1, p=[0.55, 0.15, 0.10, 0.20])[inv]

    # Allocate attacks by attack_cat cluster (0.6 affinity) and benign flows uniformly with mild rate skew
    u = rng.random(len(h))
    rand_client = rng.integers(4, size=len(h))
    atk_pref = np.array([ATTACK_CLUSTER.get(str(c), -1) for c in cats])
    is_atk = atk_pref >= 0
    # Benign flows allocated uniformly across 4 clients (independent of duration!)
    client = np.where(is_atk & (u < 0.6), atk_pref, rand_client)
    return rng, [[np.flatnonzero((client == j) & (stage == t)) for t in range(4)] for j in range(4)]


def eval_boundary_trial(seed, A, C_multi, ids, models_per_client, rng, tag):
    """Run validation -> frozen boundary selection (eps=25) -> UNSW & CICmulti test."""
    X, Y, H, K = A
    sources = []
    for j, (_, ca, h_idx, _) in enumerate(ids):
        m_loc = models_per_client[j][0]
        prob = m_loc(X[h_idx])
        sources.append((*ledger(K[h_idx], prob), max(0.05, 1 - 4 * np.mean((prob - Y[h_idx]) ** 2))))

    bounds = {}
    pol_rows, risk_rows = [], []
    domains = [("validation", A), ("UNSW", A), ("CICmulti", C_multi)]

    for dom_idx, (domain, data) in enumerate(domains):
        benefits = {}
        for j, c in enumerate(COST):
            aux = np.random.default_rng(100 * seed + j + 333)
            if domain == "validation":
                i = ids[j][2]
                distinct, ix = np.unique(H[i], return_inverse=True)
                fit = (aux.random(len(distinct)) < 0.5)[ix]
                r = aux
            elif domain == "UNSW":
                i = ids[j][3]
                r = rng
            else:
                i = rng.choice(len(C_multi[1]), 10000, replace=False)
                r = rng

            x, y, h, k = [a[i] for a in data]
            p, q = models_per_client[j][0](x), models_per_client[j][1](x)
            e, _ = reports(k, sources, j, r)
            v, w = e["full"]
            s = (q + v) / (1 + w)
            delays = (np.where(r.random(len(y)) < 0.05, 3.0, 1.0),
                      np.where(r.random(len(y)) < 0.2, 15.0, 5.0))

            if domain == "validation":
                bounds[j] = learn(q[fit], s[fit], c, y[fit], h[fit])
                use = ~fit
            else:
                use = np.ones(len(y), dtype=bool)

            q_u, s_u, p_u, v_u, w_u = q[use], s[use], p[use], v[use], w[use]
            d_u = (delays[0][use], delays[1][use])
            label = y[use]
            ref = action(q_u, c)
            draw = np.random.default_rng(910000 + seed * 10 + j + 1000000 * dom_idx)
            samples = draw.integers(len(label), size=(200, 1000))

            scores = {
                "F1": q_u,
                "F3": s_u,
                "G_0": np.where(bounds[j][cell(q_u, s_u, c)] > 0.0, s_u, q_u),
                "G_0.5": np.where(bounds[j][cell(q_u, s_u, c)] > 0.5, s_u, q_u),
            }
            if domain != "validation":
                scores["F0"] = p_u
                scores["F2"] = (p_u + v_u) / (1 + w_u)

            for pname, z in scores.items():
                diff = action(z, c) - ref
                benefit = diff * np.where(label == 1, 4.5, -2 * c * d_u[0])
                if pname in ("F1", "F3", "G_0", "G_0.5"):
                    benefits.setdefault(pname, []).append(benefit[samples].sum(1))
                out = evaluate(label, z, c, d_u)
                pol_rows.append(dict(
                    exp=tag, seed=seed, domain=domain, client=j, policy=pname,
                    change=1000 * np.mean(diff != 0), gain=1000 * benefit.mean(), **out
                ))

        for pname, a in benefits.items():
            harm = -np.min(a, axis=0)
            k_v = int((harm > 25).sum())
            risk_rows.append(dict(
                exp=tag, seed=seed, domain=domain, policy=pname, eps=25,
                violations=k_v,
                upper=beta.ppf(0.95, k_v + 1, 200 - k_v) if k_v < 200 else 1.0,
                cvar=float(np.sort(harm)[-10:].mean()),
                batch_gain=float(np.mean(a))
            ))
    return pol_rows, risk_rows


def run_seed_all(args):
    seed, A, cats, C_multi = args
    X, Y = A[:2]
    all_pol, all_risk = [], []

    # --- Experiment B: Decoupled (attack_cat) Logistic Regression ---
    rng_b, ids_b = split_decoupled(A, cats, seed)
    pools_b = [(X[s[0]], Y[s[0]]) for s in ids_b]
    loc_w, fed_w = train(pools_b)
    models_b = [
        (calibrate(X[s[1]], Y[s[1]], loc_w[j]), calibrate(X[s[1]], Y[s[1]], fed_w[j]))
        for j, s in enumerate(ids_b)
    ]
    pr, rr = eval_boundary_trial(seed, A, C_multi, ids_b, models_b, rng_b, "decoupled_logreg")
    all_pol.extend(pr); all_risk.extend(rr)

    # --- Experiment C: Nonlinear MLP-FedAvg and MLP-FedProx Safety Boundary ---
    rng_c, ids_c = split(A, seed)
    rng_mlp = np.random.default_rng(seed + 51000)
    W = train_mlp([(X[s[0]], Y[s[0]]) for s in ids_c], rng_mlp)

    def make_mlp_fn(w_mat, x_ca, y_ca):
        m = calibrate(logit(x_ca, w_mat)[:, None], y_ca, np.ones(1))
        return lambda z: m(logit(z, w_mat)[:, None])

    for m_idx, m_tag in [(1, "mlp_fedavg"), (2, "mlp_fedprox")]:
        models_m = [
            (make_mlp_fn(W[0, j], X[s[1]], Y[s[1]]), make_mlp_fn(W[m_idx, j], X[s[1]], Y[s[1]]))
            for j, s in enumerate(ids_c)
        ]
        rng_eval = np.random.default_rng(seed + 88000 + m_idx * 100)
        pr, rr = eval_boundary_trial(seed, A, C_multi, ids_c, models_m, rng_eval, m_tag)
        all_pol.extend(pr); all_risk.extend(rr)

    return seed, all_pol, all_risk


def main():
    OUT12.mkdir(exist_ok=True)
    A = arrays("A")
    cats = load_unsw_attack_cat()
    C_multi, _ = load_cic_multiday(A[2])
    assert len(cats) == len(A[1])

    pol_rows, risk_rows = [], []
    with threadpool_limits(limits=1), ThreadPoolExecutor(4) as pool:
        for seed, pr, rr in pool.map(run_seed_all, [(s, A, cats, C_multi) for s in SEEDS]):
            pol_rows.extend(pr)
            risk_rows.extend(rr)
            print(f"Completed decoupled + MLP boundary for seed {seed}", flush=True)

    df_pol = pd.DataFrame(pol_rows)
    df_risk = pd.DataFrame(risk_rows)
    df_pol.to_csv(OUT12 / "decouple_mlp_policies.csv", index=False)
    df_risk.to_csv(OUT12 / "decouple_mlp_risk.csv", index=False)

    m = df_pol.groupby(["exp", "seed", "domain", "policy"])[["change", "gain", "minutes", "loss", "unresolved"]].mean().reset_index()
    merged = df_risk.merge(m, on=["exp", "seed", "domain", "policy"])
    valid = merged.query("domain=='validation' and upper<=0.05 and gain>=0").sort_values(
        ["change", "gain", "policy"], ascending=[False, False, True])
    chosen = valid.drop_duplicates(["exp", "seed", "eps"])[["exp", "seed", "eps", "policy"]]
    final = merged.merge(chosen, on=["exp", "seed", "eps", "policy"])
    final.to_csv(OUT12 / "decouple_mlp_frozen.csv", index=False)

    for exp_name, g_exp in df_pol.groupby("exp"):
        print(f"\n================ {exp_name} ================")
        for dom in ("UNSW", "CICmulti"):
            sub = g_exp[g_exp.domain == dom].groupby(["seed", "policy"]).loss.mean().unstack()
            inter = (sub.F1 - sub.F3) - (sub.F0 - sub.F2)
            g0_f3 = sub.F3 - sub.G_0
            g0_f1 = sub.F1 - sub.G_0
            print(f"  [{dom}] F0={sub.F0.mean():.2f}, F1={sub.F1.mean():.2f}, F3={sub.F3.mean():.2f}, G0={sub.G_0.mean():.2f} | "
                  f"Inter={inter.mean():+.2f}, G0-vs-F3={g0_f3.mean():+.2f}, G0-vs-F1={g0_f1.mean():+.2f}")
        f_exp = final[final.exp == exp_name].copy()
        f_exp["active"] = f_exp.policy != "F1"
        f_exp["passed"] = f_exp.upper <= 0.05
        for dom in ("validation", "UNSW", "CICmulti"):
            gd = f_exp[f_exp.domain == dom]
            print(f"  [Boundary {dom:10s}] change={gd.change.mean():.2f}, gain={gd.gain.mean():+.2f}, "
                  f"CVaR={gd.cvar.mean():.2f}, act_pass={int((gd.active & gd.passed).sum())}, "
                  f"act_fail={int((gd.active & ~gd.passed).sum())}, det_only={int((~gd.active).sum())}")


if __name__ == "__main__":
    main()
