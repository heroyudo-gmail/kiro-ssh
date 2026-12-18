"""Gambar presentasi Paper 8 (empat klien, WCA-FedAvg dan FedPer-Cal).

Semua angka disalin dari tabel di ../paper8.md (Tabel 2, 5, 6, 8, 10, 11), karena CSV hasil
p7_01..p7_04 tidak tersimpan di repositori lokal. Jalankan: python make_gambar_p8.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle

OUT = os.path.dirname(os.path.abspath(__file__))
C_DARK, C_CIC, C_UNSW, C_TXT = "#1f4e79", "#2e75b6", "#c55a11", "#222222"


def fmt(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- skema desain (Tabel 2)
def server(ax, cx, y, w, h, color, label, units=2):
    x = cx - w / 2
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8",
                                linewidth=2, edgecolor=color, facecolor="#f7f9fc"))
    gap = 0.6
    uh = (h - gap * (units + 1)) / units
    for i in range(units):
        uy = y + gap + i * (uh + gap)
        ax.add_patch(Rectangle((x + 0.8, uy), w - 1.6, uh, linewidth=1.2, edgecolor=color, facecolor="white"))
        ax.add_patch(Circle((x + 2.0, uy + uh / 2), 0.45, color="#70ad47"))
        ax.add_patch(Circle((x + 3.4, uy + uh / 2), 0.45, color=color))
        for k in range(3):
            sx = x + w - 2.0 - k * 1.3
            ax.plot([sx, sx], [uy + uh * 0.25, uy + uh * 0.75], color="#9e9e9e", linewidth=1.4)
    ax.add_patch(Rectangle((x + 1.0, y - 0.9), 1.6, 0.9, color=color))
    ax.add_patch(Rectangle((x + w - 2.6, y - 0.9), 1.6, 0.9, color=color))
    ax.text(cx, y + h + 1.4, label, ha="center", va="center", fontsize=12, fontweight="bold", color=color)


def note(ax, x, y, w, h, color, lines, size=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.8",
                                linewidth=1.5, edgecolor=color, facecolor="white"))
    step = h / (len(lines) + 1)
    for i, ln in enumerate(lines):
        ax.text(x + 0.8, y + h - step * (i + 1), ln, ha="left", va="center", fontsize=size, color=C_TXT)


def arrow(ax, p, q, color):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=18, linewidth=1.8, color=color))


fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
ax.set_xlim(0, 100); ax.set_ylim(0, 58); ax.axis("off")
ax.text(50, 56.6, "Skema Desain Eksperimen: Empat Klien dan Satu Server Agregasi", ha="center",
        fontsize=17, fontweight="bold", color=C_DARK)
server(ax, 50, 41.5, 14, 10.0, C_DARK, "Server Agregasi", units=3)
note(ax, 60.5, 41.5, 37, 10.0, C_DARK, ["13 strategi: global, personalisasi, non-FL",
                                         "WCA-FedAvg: bobot dari MCC validasi dan \u221an",
                                         "30 ronde, satu epoch lokal per ronde"])
clients = [(12.5, C_CIC, "Klien 2017", ["CIC-IDS2017", "CICFlowMeter, 76 fitur", "Latih: 24.096 aliran", "Serangan uji: 0,132"]),
           (37.5, C_CIC, "Klien 2018", ["CSE-CIC-IDS2018", "CICFlowMeter, 76 fitur", "Latih: 24.476 aliran", "Serangan uji: 0,192"]),
           (62.5, C_CIC, "Klien 2019", ["CIC-DDoS2019", "CICFlowMeter, 76 fitur", "Latih: 10.930 aliran", "Serangan uji: 0,588"]),
           (87.5, C_UNSW, "Klien 15", ["UNSW-NB15", "Argus/Bro, 9 fitur bersama", "Latih: 15.245 aliran", "Serangan uji: 0,508"])]
for cx, col, label, lines in clients:
    server(ax, cx, 21.5, 10, 8.5, col, label)
    note(ax, cx - 11, 7.6, 22, 11.0, col, lines)
    top = 21.5 + 8.5 + 3.4
    base = 50 + (cx - 50) * 0.2
    arrow(ax, (cx - 1.4, top), (base - 1.3, 40.3), col)
    arrow(ax, (base + 1.3, 40.3), (cx + 1.4, top), C_DARK)
ax.text(50, 6.0, "Data mentah dan statistik normalisasi tetap di tiap klien; yang dipertukarkan hanya bobot model",
        ha="center", fontsize=9.5, style="italic", color="#555555")
ax.add_patch(FancyBboxPatch((3, 0.4), 94, 3.6, boxstyle="round,pad=0.3,rounding_size=1", linewidth=1.2,
                            edgecolor="#999999", facecolor="#f3f3f3"))
ax.text(50, 2.2, "Representasi F76P (76 fitur, nol untuk UNSW + indikator ekstraktor)   \u2022   "
        "batas 30.000 latih / 50.000 uji per klien   \u2022   5 seed", ha="center", va="center", fontsize=10)
save(fig, "skema_desain")

# ---------------------------------------------------------------- alur metodologi (Bagian 3.3, 5.1)
fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")
ax.text(50, 54.2, "Alur Metodologi Penelitian", ha="center", fontsize=18, fontweight="bold", color=C_DARK)
steps = [("1. Data Empat Klien", C_CIC, ["CIC-IDS2017, CSE-CIC-IDS2018", "CIC-DDoS2019 (split per hari)", "UNSW-NB15 (partisi resmi)"]),
         ("2. Praproses", C_CIC, ["Label biner, imputasi median", "Batas 30.000 latih", "dan 50.000 uji per klien"]),
         ("3. Pembersihan", C_CIC, ["Buang duplikat persis", "Uji tidak sama dengan latih", "Validasi 10% berstrata"]),
         ("4. Fitur F76P", C_CIC, ["76 fitur, nol untuk UNSW", "Indikator ekstraktor", "Log bertanda + z-score lokal"]),
         ("5. Pelatihan 13 Strategi", C_DARK, ["Non-FL, FL global,", "personalisasi, 2 usulan", "MLP sama, 30 ronde, 5 seed"]),
         ("6. Evaluasi 4 MCC", "#548235", ["Mean, Worst-Client,", "Balanced Pooled, Pooled", "Holm pada 11 kontras"]),
         ("7. Skenario Uji", "#548235", ["Data latih 1%, 5%, 20%", "Klien tanpa serangan", "PGD; transport S3"]),
         ("8. Jawaban RQ1\u2013RQ5", "#548235", ["Global vs lokal", "Klien terlemah", "Kapan FL bermanfaat"])]
bw, bh, xs, ys = 22, 15, [1.5, 26, 50.5, 75], [30.5, 7.5]
pos = [(xs[i % 4], ys[i // 4]) for i in range(8)]
for (x, y), (t, c, ls) in zip(pos, steps):
    ax.add_patch(FancyBboxPatch((x, y), bw, bh, boxstyle="round,pad=0.4,rounding_size=1.2", linewidth=2,
                                edgecolor=c, facecolor="white"))
    ax.add_patch(FancyBboxPatch((x, y + bh - 4), bw, 4, boxstyle="round,pad=0.4,rounding_size=1.2",
                                linewidth=0, facecolor=c))
    ax.text(x + bw / 2, y + bh - 2, t, ha="center", va="center", color="white", fontsize=12, fontweight="bold")
    for i, ln in enumerate(ls):
        ax.text(x + bw / 2, y + bh - 6.6 - i * 2.6, ln, ha="center", va="center", fontsize=10, color=C_TXT)
for i in (0, 1, 2, 4, 5, 6):
    (x1, y1), (x2, _) = pos[i], pos[i + 1]
    arrow(ax, (x1 + bw + 0.6, y1 + bh / 2), (x2 - 0.6, y1 + bh / 2), "#7f7f7f")
(x4, y4), (x5, y5) = pos[3], pos[4]
ym = (y4 + y5 + bh) / 2
ax.plot([x4 + bw / 2, x4 + bw / 2, x5 + bw / 2], [y4 - 0.6, ym, ym], color="#7f7f7f", linewidth=2)
arrow(ax, (x5 + bw / 2, ym), (x5 + bw / 2, y5 + bh + 0.6), "#7f7f7f")
ax.text(1.5, 2.5, "\u25a0 Persiapan data", color=C_CIC, fontsize=10.5, fontweight="bold")
ax.text(21, 2.5, "\u25a0 Pelatihan", color=C_DARK, fontsize=10.5, fontweight="bold")
ax.text(34.5, 2.5, "\u25a0 Evaluasi dan skenario uji", color="#548235", fontsize=10.5, fontweight="bold")
save(fig, "alur_metodologi")

# ---------------------------------------------------------------- rumus 4 MCC + usulan
fig, ax = plt.subplots(figsize=(13.33, 7.5), dpi=150)
ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.text(0.5, 0.96, "Empat Ukuran MCC dan Dua Metode Usulan", ha="center", fontsize=19, fontweight="bold", color=C_DARK)
rows = [("Mean MCC", r"$\frac{1}{K}\,\Sigma_k\ \mathrm{MCC}(C_k)$", "rata-rata antar-klien, bobot 1:1:1:1"),
        ("Worst-Client MCC", r"$\min_k\ \mathrm{MCC}(C_k)$", "klien terlemah (metrik fokus)"),
        ("Balanced Pooled MCC", r"$\mathrm{MCC}(\Sigma_k\ C_k / N_k)$", "gabungan setelah porsi klien disetarakan"),
        ("Pooled MCC", r"$\mathrm{MCC}(\Sigma_k\ C_k)$", "gabungan per aliran (diagnostik)"),
        ("WCA-FedAvg (usulan 1)", r"$w_k \propto \left(\max(0.05,\ 1-\max(0,\mathrm{MCC}_k^{val}))\right)^2 \sqrt{n_k}$",
         "klien dengan MCC validasi rendah diberi bobot agregasi lebih besar"),
        ("FedPer-Cal (usulan 2)", r"$W_1^{(k)} \leftarrow 0.7\,W_1^{(k)} + 0.3\,W_1^{glob}$,   $\tau_k^*=\arg\max_\tau \mathrm{MCC}_k^{val}(\tau)$",
         "lapisan masukan dicampur lunak, lalu ambang dipilih per klien")]
y = 0.83
for i, (t, f_, n_) in enumerate(rows):
    if i == 4:
        ax.plot([0.02, 0.98], [y + 0.055, y + 0.055], color="#bfbfbf", linewidth=1)
    ax.text(0.02, y, t, fontsize=13.5, fontweight="bold", color=C_DARK if i < 4 else C_UNSW, va="center")
    ax.text(0.30, y, f_, fontsize=16, va="center")
    ax.text(0.30, y - 0.06, n_, fontsize=11, color="#444444", style="italic", va="center")
    y -= 0.135
save(fig, "rumus_dan_usulan")

# ---------------------------------------------------------------- RQ1 per klien (Tabel 5)
cl = ["CIC-IDS2017", "CSE-CIC-IDS2018", "CIC-DDoS2019", "UNSW-NB15"]
lr = [0.9688, 0.8603, 0.9415, 0.5524]; fa = [0.9008, 0.8332, 0.7721, 0.4311]; lb = [0.3837, 0.2010, 0.3441, 0.0373]
fig, ax = plt.subplots(figsize=(13.33, 7.0), dpi=150)
for j, (vals, lab, col) in enumerate([(lb, "Local-best (satu model lokal)", "#f4b183"),
                                      (fa, "FedAvg (satu model global)", C_CIC),
                                      (lr, "Local-routed (model per klien)", C_DARK)]):
    for i, v in enumerate(vals):
        x = i + (j - 1) * 0.26
        ax.bar(x, v, 0.26, color=col, label=lab if i == 0 else None, edgecolor="white")
        ax.text(x, max(v, 0) + 0.015, fmt(v), ha="center", fontsize=10)
for i in range(4):
    d = lr[i] - fa[i]
    ax.text(i + 0.13, lr[i] + 0.075, f"selisih \u2212{fmt(d)}", fontsize=10.5, color="#c00000", fontweight="bold", ha="center")
ax.set_xticks(range(4)); ax.set_xticklabels(cl, fontsize=12.5); ax.set_ylim(0, 1.15)
ax.set_ylabel("MCC pada data uji klien sendiri", fontsize=12)
ax.set_title("RQ1: FedAvg di bawah model lokal di keempat klien (F76P, 5 seed)", fontsize=15, fontweight="bold", color=C_DARK)
ax.legend(fontsize=11, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.07)); ax.spines[["top", "right"]].set_visible(False)
save(fig, "hasil_rq1_per_klien")

# ---------------------------------------------------------------- RQ2 Mean vs Worst (Tabel 6)
pts = [("Terpusat", 0.8265, 0.5631, "#7f7f7f"), ("Local-routed", 0.8308, 0.5524, "#7f7f7f"),
       ("FedAvg", 0.7343, 0.4311, C_CIC), ("FedProx", 0.7304, 0.4412, C_CIC), ("FedNova", 0.7415, 0.4523, C_CIC),
       ("FedAdam", 0.7320, 0.4295, C_CIC), ("WCA-FedAvg", 0.7442, 0.4899, "#c00000"),
       ("FedPer", 0.8016, 0.4855, "#548235"), ("FedAvg+FT", 0.7726, 0.4572, "#548235"),
       ("FedAvg+Thresh", 0.7569, 0.4592, "#548235"), ("FedPer-Cal", 0.7848, 0.5017, "#c00000")]
off = {"FedProx": (-0.006, 0.006), "FedAdam": (-0.004, -0.010), "FedAvg": (0.002, -0.010), "FedNova": (0.002, 0.004),
       "Terpusat": (-0.008, 0.006), "Local-routed": (0.002, -0.010)}
fig, ax = plt.subplots(figsize=(13.33, 7.0), dpi=150)
for n, m, w, c in pts:
    big = c == "#c00000"
    ax.scatter(m, w, s=260 if big else 140, color=c, edgecolor="black" if big else "white", zorder=3,
               marker="*" if big else "o")
    dx, dy = off.get(n, (0.003, 0.004))
    ax.text(m + dx, w + dy, n, fontsize=11, fontweight="bold" if big else "normal", color=c)
ax.set_xlabel("Mean MCC (rata-rata empat klien)", fontsize=12.5)
ax.set_ylabel("Worst-Client MCC (klien terlemah)", fontsize=12.5)
ax.set_title("RQ2: Rata-rata vs klien terlemah (F76P, 5 seed; SCAFFOLD dan Local-best di luar skala)",
             fontsize=14.5, fontweight="bold", color=C_DARK)
ax.set_xlim(0.72, 0.845); ax.set_ylim(0.415, 0.575); ax.grid(alpha=0.3)
ax.scatter([], [], color=C_CIC, s=100, label="FL global"); ax.scatter([], [], color="#548235", s=100, label="personalisasi")
ax.scatter([], [], color="#7f7f7f", s=100, label="acuan non-FL"); ax.scatter([], [], color="#c00000", marker="*", s=200, label="usulan")
ax.legend(fontsize=11, loc="lower right"); ax.spines[["top", "right"]].set_visible(False)
save(fig, "hasil_rq2_mean_worst")

# ---------------------------------------------------------------- RQ3 data langka (Tabel 8 + Tabel 6 untuk 100%)
fr = [1, 5, 20, 100]
series = [("Local-routed", [0.2161, 0.2264, 0.4034, 0.5524], "#7f7f7f", "o"),
          ("FedAvg", [0.0224, -0.0587, 0.0493, 0.4311], C_CIC, "o"),
          ("WCA-FedAvg", [0.1116, 0.1533, 0.3132, 0.4899], "#f4b183", "s"),
          ("FedPer", [0.1868, 0.1972, 0.3409, 0.4855], "#548235", "o"),
          ("FedPer-Cal", [0.5112, 0.3891, 0.6403, 0.5017], "#c00000", "*")]
fig, ax = plt.subplots(figsize=(13.33, 7.0), dpi=150)
for n, v, c, mk in series:
    ax.plot(range(4), v, marker=mk, markersize=12 if mk == "*" else 8, linewidth=2.5 if c == "#c00000" else 1.8,
            color=c, label=n)
    if c == "#c00000" or n == "Local-routed":
        for i, y in enumerate(v):
            ax.text(i, y + 0.025, fmt(y), ha="center", fontsize=10, color=c, fontweight="bold")
ax.axhline(0, color="#404040", linewidth=0.8)
ax.set_xticks(range(4)); ax.set_xticklabels([f"{f}%" for f in fr], fontsize=12.5)
ax.set_xlabel("Fraksi data latih untuk pembaruan bobot (validasi tetap penuh)", fontsize=12)
ax.set_ylabel("Worst-Client MCC", fontsize=12.5)
ax.set_title("RQ3: Klien terlemah saat data latih dikurangi (5 seed)", fontsize=15, fontweight="bold", color=C_DARK)
ax.legend(fontsize=11, loc="lower right", frameon=False); ax.spines[["top", "right"]].set_visible(False)
save(fig, "hasil_rq3_data_langka")

# ---------------------------------------------------------------- RQ4 adversarial (Tabel 10)
cfg = ["FedAvg\n(tanpa pertahanan)", "FedAvg +\nUniform Adv", "FedAvg +\n1-Client Adv", "WCA-FedAvg\n+ Adv",
       "FedAvg + Uniform\nAdv + Thresh", "FedPer-Cal\n+ Adv"]
clean = [0.7320, 0.6312, 0.7054, 0.7048, 0.7474, 0.7817]
pgdm = [-0.0420, 0.3248, 0.1735, 0.3064, 0.2857, 0.5921]
pgdw = [-0.0970, -0.0933, -0.1079, -0.0478, -0.1780, 0.1953]
fig, ax = plt.subplots(figsize=(13.33, 7.0), dpi=150)
w = 0.26
for j, (vals, lab, col) in enumerate([(clean, "Clean Mean MCC", "#9dc3e6"), (pgdm, "PGD Mean MCC", C_CIC),
                                      (pgdw, "PGD Worst-Client MCC", "#c00000")]):
    for i, v in enumerate(vals):
        x = i + (j - 1) * w
        ax.bar(x, v, w, color=col, label=lab if i == 0 else None, edgecolor="white")
        ax.text(x, v + (0.015 if v >= 0 else -0.045), fmt(v), ha="center", fontsize=9.5)
ax.axhline(0, color="#404040", linewidth=1.2)
ax.set_xticks(range(6)); ax.set_xticklabels(cfg, fontsize=10.5); ax.set_ylim(-0.25, 1.0)
ax.set_ylabel("MCC", fontsize=12.5)
ax.set_title("RQ4: Ketahanan terhadap PGD white-box di ruang fitur (5 seed)", fontsize=15, fontweight="bold", color=C_DARK)
ax.legend(fontsize=11, loc="upper center", ncol=3, frameon=False); ax.spines[["top", "right"]].set_visible(False)
save(fig, "hasil_rq4_adversarial")

# ---------------------------------------------------------------- RQ5 transport S3 (Tabel 11)
st = ["FedAvg / FedProx /\nWCA-FedAvg", "SCAFFOLD", "FedPer", "FedPer-Cal"]
vol = [534.65, 544.12, 245.99, 534.65]; lat = [0.237, 0.235, 0.225, 0.234]; sd = [0.013, 0.009, 0.013, 0.012]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.33, 6.0), dpi=150)
a1.bar(range(4), vol, color=[C_CIC, "#7f7f7f", "#548235", "#c00000"])
for i, v in enumerate(vol):
    a1.text(i, v + 8, fmt(v), ha="center", fontsize=10.5)
a1.set_xticks(range(4)); a1.set_xticklabels(st, fontsize=10.5); a1.set_ylabel("KiB per ronde (4 klien, dua arah)", fontsize=11.5)
a1.set_title("(a) Volume parameter per ronde", fontsize=13, fontweight="bold", color=C_DARK)
a2.bar(range(4), lat, yerr=sd, capsize=4, color=[C_CIC, "#7f7f7f", "#548235", "#c00000"])
for i, v in enumerate(lat):
    a2.text(i, v + sd[i] + 0.004, fmt(v, 3), ha="center", fontsize=10.5)
a2.set_xticks(range(4)); a2.set_xticklabels(st, fontsize=10.5); a2.set_ylabel("detik per ronde (transport S3 saja)", fontsize=11.5)
a2.set_ylim(0, 0.3)
a2.set_title("(b) Waktu transport S3 (rata-rata \u00b1 SD, 5 ronde)", fontsize=13, fontweight="bold", color=C_DARK)
for a in (a1, a2):
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("RQ5: Biaya pertukaran parameter melalui Amazon S3", fontsize=15, fontweight="bold", color=C_DARK)
fig.tight_layout()
save(fig, "hasil_rq5_transport")
print("selesai")
