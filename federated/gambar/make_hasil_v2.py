"""Gambar versi 2 untuk slide hasil Paper 7.

- hasil_klien_lemah.png      : (kiri) MCC per klien F76P; (kanan) dumbbell skor gabungan vs skor UNSW
                               untuk F9 dan F76P. Slide 9 (RQ4).
- hasil_ketahanan_zeroshot.png: (kiri) perubahan MCC gabungan terbesar per pemeriksaan ketahanan dengan
                               batas material 0,02; (kanan) MCC zero-shot ke CIC-DDoS2019. Slide 10b.

Sumber angka:
- threenode_summary.csv (jI_01) untuk panel per klien dan dumbbell;
- paper7.md Bagian 5.3-5.5 untuk ringkasan ketahanan (jI_04, jJ_01, jJ_02) dan zero-shot
  (run_unseen_2019.py), karena CSV hasil itu tidak tersimpan di repositori lokal.
"""
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(OUT, "..", "notebooks", "02_survey-tanpaSFM", "journal_out", "threenode", "results",
                   "threenode_summary.csv")
C_DARK = "#1f4e79"
C_UNSW = "#c55a11"


def fmt(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


with open(RES, newline="", encoding="utf-8") as f:
    summ = {(r["track"], r["method"]): r for r in csv.DictReader(f) if r["variant"] == "clean"}

# ================= Slide 9 =================
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 7.0), dpi=150, gridspec_kw={"width_ratios": [1.15, 1]})
methods = [("FedAvg", "FedAvg", "#f4b183"), ("FedProx*", "FedProx", "#c55a11"),
           ("FedPer", "FedPer", "#a9d18e"), ("Central", "Terpusat", "#7f7f7f"),
           ("Local-routed", "Local-routed", "#1f4e79")]
clients = [("mcc_cic2017", "CIC-IDS2017"), ("mcc_cic2018", "CSE-CIC-IDS2018"), ("mcc_unsw", "UNSW-NB15")]
w = 0.16
for j, (m, lab, col) in enumerate(methods):
    r = summ[("F76P", m)]
    for i, (key, _) in enumerate(clients):
        v = float(r[key])
        a1.bar(i + (j - 2) * w, v, w, color=col, edgecolor="white", label=lab if i == 0 else None)
a1.axvspan(1.5, 2.5, color="#fbe5d6", zorder=0)
a1.set_xticks(range(3))
a1.set_xticklabels([c for _, c in clients], fontsize=12)
a1.set_xlim(-0.5, 2.5)
a1.set_ylim(0, 1.05)
a1.set_ylabel("MCC pada data uji klien sendiri", fontsize=12)
a1.set_title("(a) MCC per klien, trek F76P", fontsize=13.5, fontweight="bold", color=C_DARK)
a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=5, fontsize=10.5, frameon=False)
a1.spines[["top", "right"]].set_visible(False)

rows = [("FedAvg", "F9"), ("FedProx*", "F9"), ("FedAvg", "F76P"), ("FedProx*", "F76P"),
        ("FedPer", "F76P"), ("Central", "F76P"), ("Local-routed", "F76P")]
names = {"FedAvg": "FedAvg", "FedProx*": "FedProx", "FedPer": "FedPer", "Central": "Terpusat",
         "Local-routed": "Local-routed"}
for k, (m, tr) in enumerate(rows):
    y = len(rows) - 1 - k
    r = summ[(tr, m)]
    pooled, unsw = float(r["pooled"]), float(r["mcc_unsw"])
    a2.plot([unsw, pooled], [y, y], color="#bfbfbf", linewidth=4, zorder=1)
    a2.scatter([pooled], [y], s=120, color=C_DARK, zorder=2, label="skor gabungan" if k == 0 else None)
    a2.scatter([unsw], [y], s=120, color=C_UNSW, zorder=2, label="skor UNSW" if k == 0 else None)
    a2.text(pooled + 0.02, y, fmt(pooled), va="center", fontsize=10.5, color=C_DARK)
    a2.text(unsw - 0.02, y, fmt(unsw), va="center", ha="right", fontsize=10.5, color=C_UNSW)
    a2.text((pooled + unsw) / 2, y + 0.28, f"\u2212{fmt(pooled - unsw)}", ha="center", fontsize=9.5,
            color="#595959")
a2.set_yticks(range(len(rows)))
a2.set_yticklabels([f"{names[m]} ({tr})" for m, tr in rows][::-1], fontsize=11)
a2.set_xlim(0.1, 1.0)
a2.set_ylim(-0.6, len(rows) - 0.3)
a2.set_xlabel("MCC", fontsize=12)
a2.set_title("(b) Skor gabungan vs skor UNSW", fontsize=13.5, fontweight="bold", color=C_DARK)
a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2, fontsize=10.5, frameon=False)
a2.spines[["top", "right"]].set_visible(False)
fig.suptitle("Skor Gabungan Tinggi, Klien UNSW Tertinggal (data bersih, rata-rata 5 seed)",
             fontsize=16, fontweight="bold", color=C_DARK)
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"hasil_klien_lemah.{ext}"), bbox_inches="tight", facecolor="white")
plt.close(fig)

# ================= Slide 10b =================
fig, (b1, b2) = plt.subplots(1, 2, figsize=(14.5, 7.0), dpi=150, gridspec_kw={"width_ratios": [1.2, 1]})
checks = [
    ("Imputasi median latih-saja", 0.0149),
    ("Buang 2 fitur proksi\n(F7, F74P)", 0.0204),
    ("Buang uji yang sama dengan\nlatih klien lain (F9)", 0.016),
    ("Satuan durasi ke detik\n(trek 76 fitur)", 0.0002),
    ("Satuan durasi ke detik\n(trek F9/F7)", 0.073),
]
for i, (lab, v) in enumerate(checks):
    y = len(checks) - 1 - i
    col = "#548235" if v <= 0.02 else "#bf9000"
    b1.barh(y, v, color=col, height=0.6)
    b1.text(v + 0.0015, y + 0.22, fmt(v, 4), va="center", fontsize=11)
b1.axvline(0.02, color="#c00000", linestyle="--", linewidth=1.8)
b1.text(0.0205, len(checks) - 0.45, "batas material 0,02", color="#c00000", fontsize=10.5)
b1.set_yticks(range(len(checks)))
b1.set_yticklabels([lab for lab, _ in checks][::-1], fontsize=11)
b1.set_xlim(0, 0.09)
b1.set_ylim(-0.6, len(checks) - 0.1)
b1.set_xlabel("Perubahan MCC gabungan terbesar (mutlak)", fontsize=12)
b1.set_title("(a) Uji ketahanan: peringkat metode tidak berubah", fontsize=13.5, fontweight="bold", color=C_DARK)
b1.spines[["top", "right"]].set_visible(False)

zs = [("Local-best", -0.388, -0.007, 0.508), ("FedAvg", -0.415, -0.124, 0.654),
      ("FedProx", -0.359, -0.121, 0.530), ("Terpusat", -0.301, -0.062, 0.680)]
x = range(len(zs))
b2.bar([i - 0.2 for i in x], [z[1] for z in zs], 0.4, color="#9dc3e6", label="MCC, F9")
b2.bar([i + 0.2 for i in x], [z[2] for z in zs], 0.4, color="#2e75b6", label="MCC, F76P")
for i, z in enumerate(zs):
    b2.text(i - 0.2, z[1] - 0.03, fmt(z[1]), ha="center", va="top", fontsize=10)
    b2.text(i + 0.2, z[2] - 0.03, fmt(z[2]), ha="center", va="top", fontsize=10)
    b2.text(i, 0.06, f"AUC F76P\n{fmt(z[3])}", ha="center", fontsize=9.5, color="#404040")
b2.axhline(0, color="#404040", linewidth=1.2)
b2.set_xticks(list(x))
b2.set_xticklabels([z[0] for z in zs], fontsize=11.5)
b2.set_ylim(-0.5, 0.2)
b2.set_ylabel("MCC pada CIC-DDoS2019 (ambang 0,5)", fontsize=12)
b2.set_title("(b) Zero-shot ke jaringan baru: semua gagal", fontsize=13.5, fontweight="bold", color=C_DARK)
b2.legend(loc="lower right", fontsize=10.5, frameon=False)
b2.spines[["top", "right"]].set_visible(False)
fig.suptitle("Seberapa Kuat Hasilnya?", fontsize=16, fontweight="bold", color=C_DARK)
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"hasil_ketahanan_zeroshot.{ext}"), bbox_inches="tight", facecolor="white")
print("tersimpan: hasil_klien_lemah.png, hasil_ketahanan_zeroshot.png")
