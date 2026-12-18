"""Gambar skema desain eksperimen Paper 7 untuk presentasi promotor.

Server digambar sebagai ikon rak server; keterangan ada di kotak terpisah
(di samping server agregasi, di bawah server klien).
Menghasilkan skema_desain.png (dan .svg) di folder yang sama.
Angka diambil dari paper7.md (tabel ukuran data bersih).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle

OUT = os.path.dirname(os.path.abspath(__file__))

fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)  # rasio 16:9
ax.set_xlim(0, 100)
ax.set_ylim(0, 58)
ax.axis("off")

C_AGG = "#1f4e79"
C_CIC = "#2e75b6"
C_UNSW = "#c55a11"
C_TXT = "#222222"


def server(cx, y, w, h, color, label, units=3):
    """Ikon rak server: badan, beberapa unit dengan lampu dan celah, serta kaki."""
    x = cx - w / 2
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8",
                                linewidth=2, edgecolor=color, facecolor="#f7f9fc"))
    gap = 0.6
    uh = (h - gap * (units + 1)) / units
    for i in range(units):
        uy = y + gap + i * (uh + gap)
        ax.add_patch(Rectangle((x + 0.8, uy), w - 1.6, uh, linewidth=1.2, edgecolor=color,
                               facecolor="white"))
        ax.add_patch(Circle((x + 2.0, uy + uh / 2), 0.45, color="#70ad47"))
        ax.add_patch(Circle((x + 3.4, uy + uh / 2), 0.45, color=color))
        for k in range(4):
            sx = x + w - 2.2 - k * 1.4
            ax.plot([sx, sx], [uy + uh * 0.25, uy + uh * 0.75], color="#9e9e9e", linewidth=1.4)
    ax.add_patch(Rectangle((x + 1.0, y - 0.9), 1.6, 0.9, color=color))
    ax.add_patch(Rectangle((x + w - 2.6, y - 0.9), 1.6, 0.9, color=color))
    ax.text(cx, y + h + 1.4, label, ha="center", va="center", fontsize=13, fontweight="bold", color=color)


def note(x, y, w, h, color, lines, size=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.8",
                                linewidth=1.5, edgecolor=color, facecolor="white"))
    step = h / (len(lines) + 1)
    for i, ln in enumerate(lines):
        ax.text(x + 1.0, y + h - step * (i + 1), ln, ha="left", va="center", fontsize=size, color=C_TXT)


def arrow(p, q, color):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=20, linewidth=2, color=color))


ax.text(50, 56.6, "Skema Desain Eksperimen: Tiga Klien dan Satu Server Agregasi",
        ha="center", va="center", fontsize=17, fontweight="bold", color=C_AGG)

# server agregasi + keterangan di samping kanan
AGG_CX, AGG_Y, AGG_W, AGG_H = 50, 41.5, 14, 10.0
server(AGG_CX, AGG_Y, AGG_W, AGG_H, C_AGG, "Server Agregasi", units=3)
note(60.5, 41.5, 37, 10.0, C_AGG,
     ["FedAvg / FedProx: rata-rata bobot seluruh lapisan",
      "FedPer: rata-rata kecuali lapisan pertama",
      "30 ronde, satu epoch lokal per ronde"])

# server klien + keterangan di bawah
clients = [
    (16.5, C_CIC, "Klien 1: CIC-IDS2017",
     ["Ekstraktor: CICFlowMeter", "76 fitur", "Latih bersih: 78.189 aliran", "Rasio serangan uji: 0,136"]),
    (50, C_CIC, "Klien 2: CSE-CIC-IDS2018",
     ["Ekstraktor: CICFlowMeter", "76 fitur", "Latih bersih: 78.357 aliran", "Rasio serangan uji: 0,171"]),
    (83.5, C_UNSW, "Klien 3: UNSW-NB15",
     ["Ekstraktor: Argus/Bro", "Hanya 9 fitur bersama", "Latih bersih: 38.992 aliran", "Rasio serangan uji: 0,502"]),
]
CL_Y, CL_W, CL_H = 21.5, 11, 8.5
for cx, col, label, lines in clients:
    server(cx, CL_Y, CL_W, CL_H, col, label, units=2)
    note(cx - 13, 6.8, 26, 11.5, col, lines)
    ax.text(cx, 5.2, "Data mentah + statistik normalisasi tetap di klien", ha="center", va="center",
            fontsize=9, style="italic", color="#555555")
    # panah: bobot lokal naik, model global turun
    top = CL_Y + CL_H + 3.4
    base = AGG_CX + (cx - AGG_CX) * 0.22
    arrow((cx - 1.6, top), (base - 1.4, AGG_Y - 1.2), col)
    arrow((base + 1.4, AGG_Y - 1.2), (cx + 1.6, top), C_AGG)

ax.text(11, 37.2, "bobot lokal  \u03b8\u2096  \u2191", ha="center", fontsize=10.5, color=C_CIC, fontweight="bold")
ax.text(89, 37.2, "model global  \u03b8  \u2193", ha="center", fontsize=10.5, color=C_AGG, fontweight="bold")

# pita bawah
ax.add_patch(FancyBboxPatch((3, 0.4), 94, 3.6, boxstyle="round,pad=0.3,rounding_size=1",
                            linewidth=1.2, edgecolor="#999999", facecolor="#f3f3f3"))
ax.text(50, 2.2, "Trek fitur: F9 | F76P (nol untuk UNSW + indikator CIC/UNSW) | F76 (tanpa indikator)"
        "   \u2022   Pembanding: Local-only, Local-routed, Terpusat", ha="center", va="center",
        fontsize=10, color=C_TXT)

for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"skema_desain.{ext}"), bbox_inches="tight", facecolor="white")
print("tersimpan:", os.path.join(OUT, "skema_desain.png"))
