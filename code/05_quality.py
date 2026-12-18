"""Water absorption (Sections 2.6, 3.6) and the colour of darkened blocks (Section 4.4, Fig. 11)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from PIL import Image
from skimage import color
from common import style, panel_letter, OUT, DATA

# plant tests, March 2023 (24 h immersion), 5 specimens per sheet
x = pd.ExcelFile(DATA / "water_absorption_plant_2023.xlsx"); rows = []
for sh in x.sheet_names:
    t = x.parse(sh, header=None).iloc[1:6]
    for v in (t[4] - t[1]) / t[1] * 100: rows.append((sh[:10], "coal-free" if "Kömürsüz" in sh else "normal", v))
W = pd.DataFrame(rows, columns=["date", "body", "wa"])
for b, g in W.groupby("body"): print(f"{b}: n={len(g)}, mean {g.wa.mean():.2f}%, SD {g.wa.std():.2f}, range {g.wa.min():.1f}-{g.wa.max():.1f}")
same = W[W.date.isin(W[W.body == "coal-free"].date)]
a, b = same[same.body == "normal"].wa, same[same.body == "coal-free"].wa
print(f"same days: difference {a.mean()-b.mean():.2f} pp, p = {stats.ttest_ind(a, b, equal_var=False).pvalue:.2f}")
print("TSE report (external, TS EN 772-21): 6 specimens, mean 13.3% (SD 0.37) - see water_absorption_TSE_2023.pdf")

# 66 vs 69 cars
V = pd.read_csv(DATA / "water_absorption_66_69cars.csv"); V["wa"] = (V.after_24h_g - V.dry_g) / V.dry_g * 100
w69, w66 = V[V.cars == 69].wa, V[V.cars == 66].wa
t = stats.ttest_ind(w69, w66, equal_var=False); diff = w69.mean() - w66.mean()
se = np.sqrt(w69.var() / 5 + w66.var() / 5); ci = stats.t.ppf(.975, t.df) * se
print(f"69 cars {w69.mean():.2f}% ({w69.min():.2f}-{w69.max():.2f}); 66 cars {w66.mean():.2f}% ({w66.min():.2f}-{w66.max():.2f});"
      f" difference {diff:.2f} pp (95% CI {diff-ci:.2f} to {diff+ci:.2f}), Welch p = {t.pvalue:.2f}")

# colour of darkened vs normal blocks in one wall photograph (CIELAB, central 60% of each block face)
im = np.asarray(Image.open(DATA / "images" / "wall_darkening.jpg").convert("RGB")) / 255.; lab = color.rgb2lab(im)
def box(x0, x1, y0, y1, m=0.2):
    dx = (x1 - x0) * m; dy = (y1 - y0) * m; return lab[int(y0 + dy):int(y1 - dy), int(x0 + dx):int(x1 - dx)].reshape(-1, 3).mean(0)
dark = [(800, 930, 578, 655), (728, 852, 668, 752), (858, 988, 668, 752), (798, 922, 762, 842), (458, 585, 858, 940), (918, 1045, 955, 1035), (1118, 1250, 860, 940)]
norm = [(532, 660, 570, 652), (598, 725, 668, 752), (935, 1065, 572, 652), (395, 525, 668, 752), (995, 1125, 668, 752), (325, 455, 858, 940), (730, 850, 858, 940)]
D = np.array([box(*b_) for b_ in dark]); N = np.array([box(*b_) for b_ in norm]); dl = D.mean(0) - N.mean(0)
print("normal L*a*b*", N.mean(0).round(1), "dark", D.mean(0).round(1), "delta", dl.round(1), "dE", round(float(np.linalg.norm(dl)), 1))

style((8, 7, 7))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.85, 3.0), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.3))
a1.imshow(im[480:1110, 240:1300]); a1.axis("off")
for b_, c_ in [(b_, "#1f5fa8") for b_ in norm] + [(b_, "#c8551b") for b_ in dark]:
    a1.add_patch(plt.Rectangle((b_[0] - 240, b_[2] - 480), b_[1] - b_[0], b_[3] - b_[2], fill=False, ec=c_, lw=1.3))
a1.set_title("Darkened and normal 13.5 blocks in a wall", x=0.04)
xs = np.arange(3); w = 0.36
for k, (arr, col, nm) in enumerate(((N, "#1f5fa8", "normal (n = 7)"), (D, "#c8551b", "darkened (n = 7)"))):
    a2.bar(xs + (k - 0.5) * w, arr.mean(0), w, color=col, label=nm)
    for j in range(3):
        a2.plot(np.full(len(arr), xs[j] + (k - 0.5) * w) + np.random.default_rng(j).uniform(-0.08, 0.08, len(arr)), arr[:, j], "o", ms=2.5, color="0.15", zorder=3)
a2.set_xticks(xs); a2.set_xticklabels(["L*", "a*", "b*"]); a2.set_ylabel("CIELAB value"); a2.set_ylim(0, 80); a2.legend(loc="upper right", fontsize=8)
a2.set_title(f"ΔL* = {dl[0]:.1f}, ΔE = {np.linalg.norm(dl):.0f}".replace("-", "−"))
panel_letter(a1, "a", dx=0.0); panel_letter(a2, "b", dx=-0.25)
fig.savefig(OUT / "fig11_darkening_colour.png"); plt.close(fig)
