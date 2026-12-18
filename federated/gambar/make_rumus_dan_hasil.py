"""Gambar untuk presentasi Paper 7:
- rumus_mcc.png  : rumus MCC, MCC gabungan, MCC seimbang, dan MCC minimum (slide metrik).
- hasil_mcc_gabungan.png : MCC gabungan data bersih per metode dan trek fitur, rata-rata 5 seed
  dengan CI 95% (slide hasil 1).

Angka grafik dibaca dari threenode_summary.csv (hasil eksekusi nyata jI_01).
"""
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(OUT, "..", "notebooks", "02_survey-tanpaSFM", "journal_out", "threenode",
                   "results", "threenode_summary.csv")
C_DARK = "#1f4e79"

# ---------------- rumus ----------------
fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
ax.axis("off")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.text(0.5, 0.95, "Metrik Evaluasi: Matthews Correlation Coefficient (MCC)", ha="center",
        fontsize=19, fontweight="bold", color=C_DARK)
rows = [
    ("MCC satu klien",
     r"$\mathrm{MCC}=\dfrac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$",
     "Nilai -1 sampai +1; tetap adil saat data serangan dan normal tidak seimbang"),
    ("MCC gabungan (metrik utama)",
     r"$\mathrm{MCC}_{\mathrm{gab}}=\mathrm{MCC}\left(\sum_{k=1}^{3} C_k\right)$",
     "Confusion matrix ketiga klien dijumlahkan; klien besar lebih berpengaruh"),
    ("MCC gabungan seimbang",
     r"$\mathrm{MCC}_{\mathrm{seimbang}}=\mathrm{MCC}\left(\sum_{k=1}^{3} \dfrac{n_{\min}}{n_k}\,C_k\right)$",
     "Tiap klien diberi bobot total yang sama, sehingga klien kecil tidak tenggelam"),
    ("MCC minimum antar-klien",
     r"$\mathrm{MCC}_{\min}=\min_{k}\ \mathrm{MCC}(C_k)$",
     "Indikator risiko: kinerja klien yang paling lemah"),
]
y = 0.80
for title, formula, note in rows:
    ax.text(0.03, y, title, fontsize=14, fontweight="bold", color=C_DARK, va="center")
    ax.text(0.40, y, formula, fontsize=17, va="center")
    ax.text(0.40, y - 0.085, note, fontsize=11.5, color="#444444", va="center", style="italic")
    y -= 0.205
ax.text(0.5, 0.02, r"$C_k=(TP_k,FP_k,TN_k,FN_k)$: confusion matrix klien $k$ pada ambang 0,5;"
        r"  $n_k$: jumlah aliran uji klien $k$", ha="center", fontsize=11.5, color="#444444")
fig.savefig(os.path.join(OUT, "rumus_mcc.png"), bbox_inches="tight", facecolor="white")
fig.savefig(os.path.join(OUT, "rumus_mcc.svg"), bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------- grafik hasil ----------------
data = {}
with open(CSV, newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["variant"] == "clean":
            data[(r["track"], r["method"])] = (float(r["pooled"]), float(r["pooled_lo"]), float(r["pooled_hi"]))

methods = [("Local-best", "Local-best\n(satu model lokal)"),
           ("FedAvg", "FedAvg"),
           ("FedProx*", "FedProx"),
           ("FedPer", "FedPer"),
           ("Local-routed", "Local-routed\n(model per klien)"),
           ("Central", "Terpusat")]
tracks = [("F9", "#9dc3e6"), ("F76P", "#2e75b6"), ("F76", "#1f4e79")]

fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
w = 0.26
for j, (tr, col) in enumerate(tracks):
    xs, ys, el, eh = [], [], [], []
    for i, (m, _) in enumerate(methods):
        v, lo, hi = data[(tr, m)]
        xs.append(i + (j - 1) * w); ys.append(v); el.append(v - lo); eh.append(hi - v)
    ax.bar(xs, ys, w, yerr=[el, eh], capsize=3, color=col, label=tr, edgecolor="white")
    for x, v, h in zip(xs, ys, eh):
        ax.text(x, v + h + 0.012, f"{v:.2f}".replace(".", ","), ha="center", fontsize=9.5)
ax.set_xticks(range(len(methods)))
ax.set_xticklabels([lab for _, lab in methods], fontsize=12)
ax.set_ylabel("MCC gabungan (data uji ketiga klien)", fontsize=12.5)
ax.set_ylim(0, 1.0)
ax.axvspan(-0.5, 0.5, color="#fbe5d6", zorder=0)
ax.axvspan(0.5, 3.5, color="#e2f0d9", zorder=0)
ax.axvspan(3.5, 5.5, color="#ededed", zorder=0)
ax.set_xlim(-0.5, 5.5)
ax.text(0, 0.95, "tanpa FL", ha="center", fontsize=11, color="#7f3f00", fontweight="bold")
ax.text(2, 0.95, "federated learning", ha="center", fontsize=11, color="#385723", fontweight="bold")
ax.text(4.5, 0.95, "pembanding non-FL", ha="center", fontsize=11,
        color="#404040", fontweight="bold")
ax.legend(title="Trek fitur", loc="upper left", bbox_to_anchor=(0.0, 0.92), fontsize=11, title_fontsize=11)
ax.set_title("MCC Gabungan pada Data Bersih (rata-rata 5 seed, garis = CI 95%)", fontsize=16,
             fontweight="bold", color=C_DARK)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(os.path.join(OUT, "hasil_mcc_gabungan.png"), bbox_inches="tight", facecolor="white")
fig.savefig(os.path.join(OUT, "hasil_mcc_gabungan.svg"), bbox_inches="tight", facecolor="white")
print("tersimpan: rumus_mcc.png, hasil_mcc_gabungan.png")
