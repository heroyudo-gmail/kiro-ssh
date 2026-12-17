"""Print verified summary statistics for Q1 revision tables and generate:
1. Updated figure13/l13_clients.png (with explicit legend + O1..O4 / A..D clarity)
2. New figure13/l13_frontier.png (2-panel Risk-Coverage Frontier + Cross-Regime Boundary Summary)
"""
import numpy as np
import pandas as pd
from scipy.stats import t
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from l13_04_factorial import HERE, OUT as OUT04
from l13_12_frontier_multiday import OUT12

FIGDIR = HERE.parent / "figure13"
FIGDIR.mkdir(exist_ok=True)


def ci95(series):
    mu = series.mean()
    hw = t.ppf(0.975, len(series) - 1) * series.sem()
    return mu, mu - hw, mu + hw


def print_summaries():
    fp = pd.read_csv(OUT12 / "frontier_policies.csv")
    fr = pd.read_csv(OUT12 / "frontier_risk.csv").query("eps == 25")
    m = fp.groupby(["seed", "domain", "policy"])[["change", "gain", "loss", "minutes", "unresolved", "ood_rate"]].mean().reset_index()
    m = m.merge(fr, on=["seed", "domain", "policy"])

    print("=== 1. Frontier Policies Summary (eps=25) ===")
    keep_p = ["F1", "lam_0.10", "lam_0.25", "lam_0.50", "lam_0.75", "lam_1.00",
              "G_-0.25", "G_0.00", "G_0.25", "G_0.50", "G_1.00", "G_2.00", "G_0.00_ood"]
    sub = m[m["domain"].isin(["UNSW", "CIC1d", "CICmulti"]) & m["policy"].isin(keep_p)]
    print(sub.groupby(["domain", "policy"])[["change", "gain", "cvar", "upper", "ood_rate"]].mean().round(3).to_string())

    print("\n=== 2. G_0.00_ood vs G_0.00 pass counts (eps=25) ===")
    for dom in ["UNSW", "CIC1d", "CICmulti"]:
        for pol in ["G_0.00", "G_0.00_ood"]:
            g = m[(m.domain == dom) & (m.policy == pol)]
            passed = int((g.upper <= 0.05).sum())
            print(f"  {dom:9s} {pol:10s}: change={g.change.mean():.2f}, gain={g.gain.mean():+.2f}, "
                  f"CVaR={g.cvar.mean():.2f}, passed={passed}/20, ood_rate={g.ood_rate.mean():.3f}")

    print("\n=== 3. CIC-MultiDay Paired Contrasts with 95% CI ===")
    cm = fp[fp.domain == "CICmulti"].groupby(["seed", "policy"]).loss.mean().unstack()
    for name, s in [
        ("Training", ((cm.F0 - cm.F1) + (cm.F2 - cm.F3)) / 2 if "F3" in cm else ((cm.F0 - cm.F1) + (cm.F2 - cm["lam_1.00"])) / 2),
        ("Sharing", ((cm.F0 - cm.F2) + (cm.F1 - cm["lam_1.00"])) / 2),
        ("Interaction", (cm.F1 - cm["lam_1.00"]) - (cm.F0 - cm.F2)),
        ("Joint F0-F3", cm.F0 - cm["lam_1.00"]),
        ("F1-F3", cm.F1 - cm["lam_1.00"]),
        ("G0 vs F3", cm["lam_1.00"] - cm["G_0.00"]),
        ("G0 vs F1", cm.F1 - cm["G_0.00"]),
    ]:
        mu, lo, hi = ci95(s)
        print(f"  {name:14s}: {mu:+.2f} [{lo:+.2f}, {hi:+.2f}]")

    print("\n=== 4. Decoupled & MLP Paired Contrasts with 95% CI ===")
    dm = pd.read_csv(OUT12 / "decouple_mlp_policies.csv")
    for exp_name, g in dm.groupby("exp"):
        for dom in ["UNSW", "CICmulti"]:
            piv = g[g.domain == dom].groupby(["seed", "policy"]).loss.mean().unstack()
            inter = ci95((piv.F1 - piv.F3) - (piv.F0 - piv.F2))
            g0_f3 = ci95(piv.F3 - piv.G_0)
            g0_f1 = ci95(piv.F1 - piv.G_0)
            print(f"  {exp_name:16s} {dom:8s}: Inter={inter[0]:+.2f} [{inter[1]:+.2f},{inter[2]:+.2f}] | "
                  f"G0-F3={g0_f3[0]:+.2f} [{g0_f3[1]:+.2f},{g0_f3[2]:+.2f}] | "
                  f"G0-F1={g0_f1[0]:+.2f} [{g0_f1[1]:+.2f},{g0_f1[2]:+.2f}]")
    return m


def update_clients_fig():
    colors = ["#155E75", "#B45309", "#6D4A93", "#177B57"]
    v = pd.read_csv(OUT04 / "paired_loss.csv").query("mode=='shift' and domain=='UNSW' and profile=='varied'")
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
    for idx_ax, (ax, label, title) in enumerate(zip(
        axs, ["joint", "fed_share"], ["Joint benefit vs. local", "Sharing benefit after federation"]
    )):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="x", color="#D4DBE3", lw=0.65)
        ax.set_axisbelow(True)
        ax.axvline(0, color="#263747", lw=1)
        for i in range(4):
            r = v.loc[v.client == i, label].to_numpy()
            ax.scatter(r, i + np.linspace(-0.16, 0.16, len(r)), color=colors[i], s=18, alpha=0.68,
                       label="Single partition (seed)" if (idx_ax == 0 and i == 0) else None)
            ax.scatter(r.mean(), i, marker="D", s=64, color="#17273B", edgecolor="white", zorder=5,
                       label="Recipient mean" if (idx_ax == 0 and i == 0) else None)
        ax.set_yticks(range(4), ["Org-1", "Org-2", "Org-3", "Org-4"])
        ax.invert_yaxis()
        ax.set_title(title, loc="left", weight="bold")
        ax.set_xlabel("Loss reduction per 1,000 flows")
        ax.margins(y=0.15)
    handles, labels = axs[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncol=2, frameon=False)
    fig.savefig(FIGDIR / "l13_clients.png", dpi=220)
    plt.close(fig)
    print("Updated figure13/l13_clients.png")


def make_frontier_fig(m):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6), layout="constrained")

    # --- Panel A: Risk-Coverage Frontier (UNSW vs CIC-MultiDay) ---
    lam_pols = ["F1", "lam_0.10", "lam_0.25", "lam_0.50", "lam_0.75", "lam_1.00"]
    g_pols = ["G_2.00", "G_1.00", "G_0.50", "G_0.25", "G_0.00", "G_-0.25"]

    for dom, col_lam, col_g, dlabel in [
        ("UNSW", "#155E75", "#117568", "UNSW"),
        ("CICmulti", "#B45309", "#B54826", "CIC-MultiDay"),
    ]:
        sub = m[m.domain == dom].groupby("policy")[["change", "cvar", "gain"]].mean()
        # Fusion scaling curve
        xl = [sub.loc[p, "change"] for p in lam_pols]
        yl = [sub.loc[p, "cvar"] for p in lam_pols]
        ax1.plot(xl, yl, "--o", color=col_lam, lw=1.7, ms=4.5, alpha=0.8, label=f"{dlabel}: λ-scaling")
        # RACE-Fusion margin curve
        xg = [sub.loc[p, "change"] for p in g_pols]
        yg = [sub.loc[p, "cvar"] for p in g_pols]
        ax1.plot(xg, yg, "-s", color=col_g, lw=2.2, ms=5.5, label=f"{dlabel}: RACE-Fusion ($G_m$)")
        # OOD guard point
        xo = sub.loc["G_0.00_ood", "change"]
        yo = sub.loc["G_0.00_ood", "cvar"]
        ax1.scatter([xo], [yo], marker="*", s=160, color=col_g, edgecolor="#17273B", lw=0.8, zorder=6,
                    label=f"{dlabel}: $G_0$ + OOD guard")

    ax1.set_xlabel("Action changes per 1,000 flows, $\\mathcal{C}(\\pi)$")
    ax1.set_ylabel("Worst-off recipient CVaR 95% (loss units)")
    ax1.set_title("A. Empirical risk–coverage frontier", loc="left", weight="bold")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(color="#E2E8F0", lw=0.65)
    ax1.set_axisbelow(True)
    ax1.legend(fontsize=7.8, frameon=True, facecolor="white", framealpha=0.9, loc="upper left")

    # --- Panel B: Cross-Regime Active Safety Boundary Pass Rates (eps=25) ---
    f_exp = pd.read_csv(OUT12 / "frozen_expanded_no_ood.csv").query("eps == 25")
    f_dm = pd.read_csv(OUT12 / "decouple_mlp_frozen.csv").query("eps == 25")

    bars = []
    def add_bar(label, df_sub):
        n = len(df_sub)
        active = df_sub.change > 0
        ok = df_sub.upper <= 0.05
        bars.append((
            label,
            100.0 * (active & ok).sum() / n,
            100.0 * (active & ~ok).sum() / n,
            100.0 * (~active).sum() / n,
        ))

    add_bar("Exp.\nUNSW", f_exp[f_exp.domain == "UNSW"])
    add_bar("Exp.\nCIC-M", f_exp[f_exp.domain == "CICmulti"])
    add_bar("MLP-Avg\nUNSW", f_dm[(f_dm.exp == "mlp_fedavg") & (f_dm.domain == "UNSW")])
    add_bar("MLP-Avg\nCIC-M", f_dm[(f_dm.exp == "mlp_fedavg") & (f_dm.domain == "CICmulti")])
    add_bar("MLP-Prox\nUNSW", f_dm[(f_dm.exp == "mlp_fedprox") & (f_dm.domain == "UNSW")])
    add_bar("MLP-Prox\nCIC-M", f_dm[(f_dm.exp == "mlp_fedprox") & (f_dm.domain == "CICmulti")])
    add_bar("Decoup.\nUNSW", f_dm[(f_dm.exp == "decoupled_logreg") & (f_dm.domain == "UNSW")])
    add_bar("Decoup.\nCIC-M", f_dm[(f_dm.exp == "decoupled_logreg") & (f_dm.domain == "CICmulti")])

    x = np.arange(len(bars))
    p_pass = np.array([b[1] for b in bars])
    p_fail = np.array([b[2] for b in bars])
    p_det = np.array([b[3] for b in bars])

    ax2.bar(x, p_pass, color="#117568", width=0.64, label="Active, passed")
    ax2.bar(x, p_fail, bottom=p_pass, color="#B54826", width=0.64, label="Active, failed")
    ax2.bar(x, p_det, bottom=p_pass + p_fail, color="#CFD9E4", width=0.64, label="No change")
    for i in range(len(bars)):
        if p_pass[i] >= 10:
            ax2.text(i, p_pass[i] / 2, f"{p_pass[i]:.0f}%", ha="center", va="center", color="white", fontsize=8, weight="bold")
        if p_fail[i] >= 10:
            ax2.text(i, p_pass[i] + p_fail[i] / 2, f"{p_fail[i]:.0f}%", ha="center", va="center", color="white", fontsize=8, weight="bold")
        if p_det[i] >= 10:
            ax2.text(i, p_pass[i] + p_fail[i] + p_det[i] / 2, f"{p_det[i]:.0f}%", ha="center", va="center", color="#182839", fontsize=8, weight="bold")

    ax2.set_xticks(x, [b[0] for b in bars], fontsize=7.8)
    ax2.set_ylabel("Share of partitions (%)")
    ax2.set_ylim(0, 105)
    ax2.set_title("B. Cross-Regime Boundary Checks (ε = 25)", loc="left", weight="bold")
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=3, frameon=False, fontsize=8)

    fig.savefig(FIGDIR / "l13_frontier.png", dpi=220)
    plt.close(fig)
    print("Created figure13/l13_frontier.png")


if __name__ == "__main__":
    m = print_summaries()
    update_clients_fig()
    make_frontier_fig(m)
