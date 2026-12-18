"""Gambar hasil 2 dan hasil 3 untuk presentasi Paper 7.

- hasil_per_klien.png : MCC per klien (CIC2017, CIC2018, UNSW) pada trek F76P, data bersih,
  rata-rata 5 seed dengan CI 95% untuk UNSW (slide hasil 2, RQ4).
- hasil_fitur_normalisasi.png : efek zero-padding (F76P - F9) dan penalti salah statistik
  normalisasi, selisih berpasangan dengan CI 95% (slide hasil 3, RQ3).

Angka dibaca dari threenode_summary.csv, threenode_contrasts.csv, dan norm_contrasts.csv
(hasil eksekusi nyata jI_01 dan jI_02).
"""
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(OUT, "..", "notebooks", "02_survey-tanpaSFM", "journal_out")
C_DARK = "#1f4e79"


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fmt(v):
    return f"{v:.2f}".replace(".", ",")


# ---------------- hasil 2: per klien ----------------
summ = {(r["track"], r["method"]): r for r in read(os.path.join(RES, "threenode", "results", "threenode_summary.csv"))
        if r["variant"] == "clean"}
methods = [("FedAvg", "FedAvg", "#f4b183"), ("FedProx*", "FedProx", "#c55a11"),
           ("FedPer", "FedPer", "#a9d18e"), ("Central", "Terpusat", "#7f7f7f"),
           ("Local-routed", "Local-routed", "#1f4e79")]
clients = [("mcc_cic2017", "CIC-IDS2017"), ("mcc_cic2018", "CSE-CIC-IDS2018"), ("mcc_unsw", "UNSW-NB15")]

fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
w = 0.16
for j, (m, lab, col) in enumerate(methods):
    r = summ[("F76P", m)]
    for i, (key, _) in enumerate(clients):
        v = float(r[key]); lo = float(r[key + "_lo"]); hi = float(r[key + "_hi"])
        x = i + (j - 2) * w
        ax.bar(x, v, w, color=col, edgecolor="white", label=lab if i == 0 else None,
               yerr=[[v - lo], [hi - v]], capsize=3)
        ax.text(x, hi + 0.015, fmt(v), ha="center", fontsize=9.5)
ax.axvspan(1.5, 2.5, color="#fbe5d6", zorder=0)
ax.text(2, 0.97, "klien lemah", ha="center", fontsize=12, color="#7f3f00", fontweight="bold")
ax.set_xticks(range(3))
ax.set_xticklabels([c for _, c in clients], fontsize=13)
ax.set_xlim(-0.5, 2.5)
ax.set_ylim(0, 1.05)
ax.set_ylabel("MCC pada data uji klien sendiri", fontsize=12.5)
ax.legend(loc="lower left", fontsize=11, ncol=5, frameon=False, bbox_to_anchor=(0.0, -0.17))
ax.set_title("MCC per Klien, Trek F76P (data bersih, 5 seed, garis = CI 95%)", fontsize=16,
             fontweight="bold", color=C_DARK)
ax.spines[["top", "right"]].set_visible(False)
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"hasil_per_klien.{ext}"), bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------- hasil 3: zero-padding dan normalisasi ----------------
con = {(r["track"], r["contrast"]): r for r in read(os.path.join(RES, "threenode", "results", "threenode_contrasts.csv"))
       if r["variant"] == "clean"}
nor = {(r["track"], r["contrast"]): r for r in read(os.path.join(RES, "threenode_norm", "results", "norm_contrasts.csv"))
       if r["variant"] == "clean" and r["metric"] == "pooled"}
rows = [
    ("Zero-padding (F76P \u2212 F9): FedAvg", con[("F76P", "FedAvg: F76P - F9")], "#2e75b6"),
    ("Zero-padding (F76P \u2212 F9): FedProx", con[("F76P", "FedProx*: F76P - F9")], "#2e75b6"),
    ("Zero-padding (F76P \u2212 F9): FedPer", con[("F76P", "FedPer: F76P - F9")], "#2e75b6"),
    ("Zero-padding (F76P \u2212 F9): Terpusat", con[("F76P", "Central: F76P - F9")], "#2e75b6"),
    ("Indikator klien (F76P \u2212 F76): FedAvg", con[("F76P", "FedAvg: F76P - F76 (indikator)")], "#9dc3e6"),
    ("Normalisasi bersama \u2212 lokal: FedAvg, F9", nor[("F9", "N1 norm bersama vs lokal (FedAvg)")], "#a9d18e"),
    ("Salah statistik saat uji: FedAvg, F9", nor[("F9", "N2 penalti uji bersama pada model norm lokal")], "#c00000"),
    ("Salah statistik saat uji: FedAvg, F76P", nor[("F76P", "N2 penalti uji bersama pada model norm lokal")], "#c00000"),
]
fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
n = len(rows)
for i, (lab, r, col) in enumerate(rows):
    y = n - 1 - i
    d, lo, hi = float(r["diff"]), float(r["lo"]), float(r["hi"])
    ax.barh(y, d, color=col, height=0.6)
    ax.plot([lo, hi], [y, y], color="black", linewidth=1.6)
    ax.plot([lo, lo], [y - 0.12, y + 0.12], color="black", linewidth=1.6)
    ax.plot([hi, hi], [y - 0.12, y + 0.12], color="black", linewidth=1.6)
    tx = hi + 0.012 if d >= 0 else lo - 0.012
    ax.text(tx, y, f"{d:+.3f}".replace(".", ","), va="center", ha="left" if d >= 0 else "right", fontsize=11)
ax.axvline(0, color="#404040", linewidth=1.2)
ax.set_yticks(range(n))
ax.set_yticklabels([lab for lab, _, _ in rows][::-1], fontsize=11.5)
ax.set_xlim(-0.46, 0.24)
ax.set_xlabel("Selisih MCC gabungan (berpasangan antar-seed, garis = CI 95%)", fontsize=12)
ax.set_title("Efek Representasi Fitur dan Normalisasi (data bersih)", fontsize=16, fontweight="bold", color=C_DARK)
ax.text(0.12, n - 0.35, "membantu \u2192", fontsize=11, color="#385723", fontweight="bold", ha="center")
ax.text(-0.25, n - 0.35, "\u2190 merugikan", fontsize=11, color="#c00000", fontweight="bold", ha="center")
ax.set_ylim(-0.6, n + 0.1)
ax.spines[["top", "right"]].set_visible(False)
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"hasil_fitur_normalisasi.{ext}"), bbox_inches="tight", facecolor="white")
print("tersimpan: hasil_per_klien.png, hasil_fitur_normalisasi.png")
