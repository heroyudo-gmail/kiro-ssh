"""Gambar alur metodologi penelitian Paper 7, versi B (alternatif untuk dipilih promotor/penyaji).

Bedanya dengan versi A (make_alur_metodologi_A.py):
- ada pita "0. Studi Pendahuluan" (eksperimen dua klien dan probe praproses/optimizer satu seed);
- kotak 7 menjadi "Analisis Tambahan dan Uji Ketahanan" dan memuat uji normalisasi bersama vs lokal.

Menghasilkan alur_metodologi_B.png (dan .svg) di folder yang sama.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.dirname(os.path.abspath(__file__))

fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)  # rasio 16:9
ax.set_xlim(0, 100)
ax.set_ylim(0, 62)
ax.axis("off")

C_PRE = "#7f6000"
C_DATA = "#2e75b6"
C_RUN = "#1f4e79"
C_EVAL = "#548235"
C_TXT = "#222222"

ax.text(50, 60.3, "Alur Metodologi Penelitian", ha="center", va="center",
        fontsize=18, fontweight="bold", color=C_RUN)

# pita 0: studi pendahuluan
ax.add_patch(FancyBboxPatch((1.5, 50.2), 97, 6.2, boxstyle="round,pad=0.3,rounding_size=1",
                            linewidth=2, edgecolor=C_PRE, facecolor="#fff2cc"))
ax.text(50, 54.6, "0. Studi Pendahuluan (Lampiran A dan B)", ha="center", va="center",
        fontsize=12.5, fontweight="bold", color=C_PRE)
ax.text(50, 51.9, "Eksperimen dua klien  \u2022  probe satu seed: memilih log bertanda + Adam"
        "  \u2022  setelan dibekukan untuk studi tiga klien", ha="center", va="center", fontsize=10, color=C_TXT)

steps = [
    ("1. Data Mentah", C_DATA,
     ["CIC-IDS2017, CSE-CIC-IDS2018", "(CSV CICFlowMeter)", "UNSW-NB15", "(partisi resmi)"]),
    ("2. Praproses", C_DATA,
     ["Label biner", "Imputasi median", "Split 70/30 (CIC), resmi (UNSW)", "Batas 100.000 latih"]),
    ("3. Pembersihan Data", C_DATA,
     ["Buang duplikat persis", "Uji tidak sama dengan latih", "Validasi 10%", "(hanya untuk seleksi)"]),
    ("4. Representasi Fitur", C_DATA,
     ["F9, F76P, F76", "Log bertanda", "z-score per klien", "(statistik latih sendiri)"]),
    ("5. Pelatihan", C_RUN,
     ["Local-only, Local-routed", "FedAvg, FedProx, FedPer", "Terpusat", "MLP sama, 5 seed"]),
    ("6. Evaluasi", C_EVAL,
     ["MCC gabungan", "MCC per klien dan minimum", "Ambang 0,5", "Selisih berpasangan + Holm"]),
    ("7. Analisis Tambahan", C_EVAL,
     ["Normalisasi bersama vs lokal", "Duplikat lintas-klien", "Imputasi, proksi, satuan",
      "Zero-shot CIC-DDoS2019"]),
    ("8. Jawaban RQ", C_EVAL,
     ["RQ1: FL vs lokal", "RQ2: model global vs terpusat", "RQ3: fitur dan normalisasi", "RQ4: klien lemah"]),
]

bw, bh = 22, 17
xs = [1.5, 26, 50.5, 75]
ys = [27.5, 4.5]


def draw(x, y, title, color, lines):
    ax.add_patch(FancyBboxPatch((x, y), bw, bh, boxstyle="round,pad=0.4,rounding_size=1.2",
                                linewidth=2, edgecolor=color, facecolor="white"))
    ax.add_patch(FancyBboxPatch((x, y + bh - 4.0), bw, 4.0, boxstyle="round,pad=0.4,rounding_size=1.2",
                                linewidth=0, facecolor=color))
    ax.text(x + bw / 2, y + bh - 2.0, title, ha="center", va="center", color="white",
            fontsize=12.5, fontweight="bold")
    for i, ln in enumerate(lines):
        ax.text(x + bw / 2, y + bh - 6.4 - i * 2.55, ln, ha="center", va="center",
                color=C_TXT, fontsize=10)


def arrow(p, q, color="#7f7f7f"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=22, linewidth=2.2, color=color))


pos = [(xs[i % 4], ys[i // 4]) for i in range(8)]
for (x, y), (title, col, lines) in zip(pos, steps):
    draw(x, y, title, col, lines)

# pita 0 ke langkah 1
arrow((xs[0] + bw / 2, 49.6), (xs[0] + bw / 2, ys[0] + bh + 0.6), color=C_PRE)
for i in range(3):
    (x1, y1), (x2, _) = pos[i], pos[i + 1]
    arrow((x1 + bw + 0.6, y1 + bh / 2), (x2 - 0.6, y1 + bh / 2))
(x4, y4), (x5, y5) = pos[3], pos[4]
ymid = (y4 + y5 + bh) / 2
ax.plot([x4 + bw / 2, x4 + bw / 2, x5 + bw / 2], [y4 - 0.6, ymid, ymid], color="#7f7f7f",
        linewidth=2.2, solid_capstyle="round")
arrow((x5 + bw / 2, ymid), (x5 + bw / 2, y5 + bh + 0.6))
for i in range(4, 7):
    (x1, y1), (x2, _) = pos[i], pos[i + 1]
    arrow((x1 + bw + 0.6, y1 + bh / 2), (x2 - 0.6, y1 + bh / 2))

ax.text(1.5, 1.2, "\u25a0 Studi pendahuluan", color=C_PRE, fontsize=10.5, fontweight="bold")
ax.text(21, 1.2, "\u25a0 Persiapan data", color=C_DATA, fontsize=10.5, fontweight="bold")
ax.text(37.5, 1.2, "\u25a0 Pelatihan model", color=C_RUN, fontsize=10.5, fontweight="bold")
ax.text(54.5, 1.2, "\u25a0 Evaluasi dan analisis", color=C_EVAL, fontsize=10.5, fontweight="bold")

for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"alur_metodologi_B.{ext}"), bbox_inches="tight", facecolor="white")
print("tersimpan:", os.path.join(OUT, "alur_metodologi_B.png"))
