"""Car-rate analysis (Sections 3.5, 3.6, 3.8), Figs 5, 6, 7 and 10.

Single-product days of the 13.5 block at 55-69 cars (1,411 days); 69 cars is the highest rate run.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd, statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from scipy import stats
from common import (load_daily, single_product_135, car_group, GROUP_X, style, panel_letter, OUT, DATA,
                    T_PER_CAR, CARS_IN_KILN, CO2_KG_PER_SM3)

d = load_daily(); allg = load_daily(all_days=True)
s = single_product_135(d); s["grp"] = s.cars.map(car_group)
print("single-product days:", len(s), "max cars:", s.cars.max())
HAC = dict(cov_type="HAC", cov_kwds={"maxlags": 7})

# --- group effects relative to 66 cars (Fig. 5a, Fig. 10b points)
mg = smf.ols("gpt ~ C(grp, Treatment('66')) + C(year) + s1 + c1", s).fit(**HAC)
ref = s[s.grp == "66"].gpt.mean()
R = []
for k, xp in GROUP_X.items():
    if k == "66": R.append((k, xp, ref, ref, ref, 0, 0, 0, (s.grp == k).sum())); continue
    nm = f"C(grp, Treatment('66'))[T.{k}]"; c = mg.params[nm]; lo, hi = mg.conf_int().loc[nm]
    R.append((k, xp, ref + c, ref + lo, ref + hi, 100 * c / ref, 100 * lo / ref, 100 * hi / ref, (s.grp == k).sum()))
R = pd.DataFrame(R, columns=["group", "x", "G", "lo", "hi", "pct", "pct_lo", "pct_hi", "days"])
print(R.round(2).to_string(index=False)); R.to_csv(OUT / "car_rate_groups.csv", index=False)

# --- stable days: same car rate on the day before and after (full calendar)
cal = allg.cars
s["stable"] = [(cal.get(t - pd.Timedelta(days=1)) == v) and (cal.get(t + pd.Timedelta(days=1)) == v) for t, v in s.cars.items()]
st = s[s.stable]
ms = smf.ols("gpt ~ C(grp, Treatment('66')) + C(year) + s1 + c1", st).fit(**HAC)
nm = "C(grp, Treatment('66'))[T.69]"
print(f"stable days {len(st)}: 69 vs 66 = {ms.params[nm]:.2f} Sm3/t ({ms.conf_int().loc[nm,0]:.2f} to {ms.conf_int().loc[nm,1]:.2f}),"
      f" {100*ms.params[nm]/st[st.grp=='66'].gpt.mean():.1f}%")

# --- linear slope over 60-69 cars, total daily gas per car, energy branch
s6 = s[s.cars >= 60]
sl = smf.ols("gpt ~ cars + C(year) + s1 + c1", s6).fit(**HAC)
print(f"slope gas/t per car {sl.params.cars:.2f} ({sl.conf_int().loc['cars',0]:.2f} to {sl.conf_int().loc['cars',1]:.2f})")
m = smf.ols("gas_kiln_sm3 ~ cars + C(year) + s1 + c1", s6).fit(**HAC)
b = m.params.cars; blo, bhi = m.conf_int().loc["cars"]
tpc = (s.output_t_catalogue / s.cars).median()
G66 = m.predict(s6.assign(cars=66)).mean(); a = G66 - b * 66
print(f"daily gas per car {b:.1f} ({blo:.1f}-{bhi:.1f}); gas at 66 cars {G66:.0f}; fixed a {a:.0f}; t/car {tpc:.2f}")
def G(n, bb=b): return (G66 - bb * 66 + bb * n) / (tpc * n)
for y, sy in s6.groupby("year"):
    if sy.cars.nunique() > 2:
        my = smf.ols("gpt ~ cars + s1 + c1", sy).fit()
        print("year", y, "slope", round(my.params.cars, 2), "n", len(sy), "cars", sy.cars.min(), "-", sy.cars.max())

for n in (55, 66, 69):
    r = CARS_IN_KILN * 24 / n; print(f"{n} cars: {T_PER_CAR*n:.1f} t/day, residence {r:.1f} h, firing zone (25 of 93 m) {r*25/93:.2f} h")
print(f"CO2: 1.13 Sm3/t x {CO2_KG_PER_SM3:.2f} = {1.13*CO2_KG_PER_SM3:.1f} kg CO2/t")

# --- strength and firing loss (Section 3.6)
B = pd.read_csv(DATA / "strength_tests_linked.csv", parse_dates=["d_fire"]); B["yil"] = B.d_fire.dt.year
B50 = B[B.vagon >= 50].copy()
ms = smf.ols("strength_mean ~ vagon + C(yil)", B50).fit(cov_type="HC3")
lo95 = ms.conf_int(0.05).loc["vagon"]; lo90 = ms.conf_int(0.10).loc["vagon"]; mean = B50.strength_mean.mean()
print(f"strength slope {ms.params.vagon:+.3f} ({lo95[0]:+.3f} to {lo95[1]:+.3f}), p={ms.pvalues.vagon:.2f}, n={len(B50)}")
print(f"66->69 cars: 95% lower bound {3*lo95[0]:.3f} N/mm2 ({100*3*lo95[0]/mean:.1f}%), non-inferiority (90% CI) {3*lo90[0]:.3f} N/mm2 ({100*3*lo90[0]/mean:.1f}%)")
mf = smf.ols("fire_loss_pct ~ vagon + C(yil)", B50).fit(cov_type="HC3")
print(f"firing loss slope {mf.params.vagon:+.3f} ({mf.conf_int().loc['vagon',0]:+.3f} to {mf.conf_int().loc['vagon',1]:+.3f})")

# ---------------- figures
# Fig. 5
style((9, 8, 7))
B50["dev"] = B50.strength_mean - B50.groupby("yil").strength_mean.transform("mean")
S = B50.groupby(pd.cut(B50.vagon, [49, 60, 63, 65, 66, 67, 68, 75]), observed=True).dev.agg(["count", "mean", "sem"]).reset_index()
S["x"] = [57, 62, 64.5, 66, 67, 68, 69][:len(S)]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.6, 5.4), sharex=True, gridspec_kw=dict(hspace=0.35))
a1.errorbar(R.x, R.pct, yerr=[R.pct - R.pct_lo, R.pct_hi - R.pct], fmt="o", ms=4, color="#1f5fa8", elinewidth=1, capsize=0)
a1.axhline(0, color="0.75", lw=0.8); a1.set_ylabel("Kiln gas per tonne\nvs 66 cars (%)"); a1.set_title("Gas per tonne falls as the car rate rises")
a1.text(0.02, 0.06, f"n = {len(s):,} single-product days, 2017–2026", transform=a1.transAxes, fontsize=8, color="0.35")
a2.errorbar(S.x, S["mean"], yerr=1.96 * S["sem"], fmt="s", ms=4, color="#7a3e9d", elinewidth=1, capsize=0)
a2.axhline(0, color="0.75", lw=0.8); a2.set_ylabel("Compressive strength\nvs year mean (N/mm²)"); a2.set_xlabel("Kiln cars per day on the firing date")
a2.set_title("Compressive strength does not fall with car rate"); a2.set_ylim(-0.7, 1.0)
a2.text(0.02, 0.94, f"n = {len(B50)} tests fired at ≥ 50 cars, 3 specimens each\nmean {mean:.2f} N/mm²", transform=a2.transAxes, fontsize=8, color="0.35", va="top")
panel_letter(a1, "a", dx=-0.22); panel_letter(a2, "b", dx=-0.22)
fig.savefig(OUT / "fig05_gas_strength_car_rate.png"); plt.close(fig)

# Fig. 6
labs = ["55–59", "60–62", "63–64", "65", "66", "67", "68", "69"]
s["g2"] = pd.cut(s.cars, [54, 59, 62, 64, 65, 66, 67, 68, 69], labels=labs)
H = s.groupby(["year", "g2"], observed=False).gpt.median().unstack(); N = s.groupby(["year", "g2"], observed=False).size().unstack()
Hm = H.where(N >= 5); rel = Hm.sub(Hm["66"], axis=0).div(Hm["66"], axis=0) * 100
fig, ax = plt.subplots(figsize=(4.8, 3.6))
im = ax.imshow(rel.values, cmap="RdBu_r", vmin=-10, vmax=10, aspect="auto")
for i in range(rel.shape[0]):
    for j in range(rel.shape[1]):
        v = rel.values[i, j]
        ax.text(j, i, (f"{v:+.0f}".replace("-", "−") if labs[j] != "66" else "0") if np.isfinite(v) else "–", ha="center", va="center", fontsize=8,
                color=("white" if np.isfinite(v) and abs(v) > 6 else "black") if np.isfinite(v) else "0.6")
ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs); ax.set_yticks(range(len(rel.index))); ax.set_yticklabels(rel.index)
ax.set_xlabel("Kiln cars per day"); cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.03); cb.set_label("Gas per tonne vs 66 cars, same year (%)"); cb.set_ticks([-10, -5, 0, 5, 10])
ax.set_title("Lower rates cost more gas per tonne in most years")
for sp in ax.spines.values(): sp.set_visible(False)
fig.savefig(OUT / "fig06_heatmap_year_cars.png"); plt.close(fig)

# Fig. 7
L_ = B50.copy(); L_["dl"] = L_.fire_loss_pct - L_.groupby("yil").fire_loss_pct.transform("mean")
L_ = L_.groupby(pd.cut(L_.vagon, [49, 60, 63, 65, 66, 67, 68, 75]), observed=True).dl.agg(["mean", "sem"]).reset_index(); L_["x"] = [57, 62, 64.5, 66, 67, 68, 69]
ac = s[(s.coal_kg > 0) & (s.year >= 2021)].copy(); ac["coal_t"] = ac.coal_kg / ac.output_t_catalogue
Cg = ac.groupby("grp").coal_t.agg(["median", "size", lambda v: v.quantile(.25), lambda v: v.quantile(.75)]).reset_index()
Cg.columns = ["grp", "med", "n", "q1", "q3"]; Cg["x"] = Cg.grp.map(GROUP_X); Cg = Cg[Cg.n >= 10]
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(6.85, 2.7), gridspec_kw=dict(wspace=0.62))
cr = np.linspace(55, 69, 50); a1.plot(cr, CARS_IN_KILN * 24 / cr, color="#1f5fa8", lw=1.5)
for c_, dx_, dy_, ha_ in ((55, 0.4, 0.15, "left"), (66, 0.4, 0.15, "left"), (69, -0.4, -0.35, "right")):
    a1.plot(c_, 33 * 24 / c_, "o", color="#1f5fa8", ms=4); a1.text(c_ + dx_, 33 * 24 / c_ + dy_, f"{33*24/c_:.1f} h", fontsize=8, va="bottom" if dy_ > 0 else "top", ha=ha_)
a1.set_xlabel("Kiln cars per day"); a1.set_ylabel("Residence time (h)"); a1.set_title("Residence time −20%"); a1.set_ylim(10.5, 15.2)
a2.errorbar(L_.x, L_["mean"], yerr=1.96 * L_["sem"], fmt="s", ms=4, color="#7a3e9d", elinewidth=1, capsize=0); a2.axhline(0, color="0.75", lw=0.8)
a2.set_xlabel("Kiln cars per day"); a2.set_ylabel("Firing loss vs year mean (pp)"); a2.set_title("Firing loss unchanged")
a3.errorbar(Cg.x, Cg.med, yerr=[Cg.med - Cg.q1, Cg.q3 - Cg.med], fmt="D", ms=3.5, color="#8a5a2b", elinewidth=1, capsize=0)
a3.set_xlabel("Kiln cars per day"); a3.set_ylabel("Admixed coal (kg/t)"); a3.set_title("Coal per tonne falls")
for ax_, l_ in zip((a1, a2, a3), "abc"): panel_letter(ax_, l_, dx=-0.38)
fig.savefig(OUT / "fig07_carrate_effects.png"); plt.close(fig)

# Fig. 10
style((8, 7, 7))
nn = np.linspace(60, 69, 200); scale = ref / G(66); Gc = G(nn) * scale
Glo = np.minimum(G(nn, blo), G(nn, bhi)) * scale; Ghi = np.maximum(G(nn, blo), G(nn, bhi)) * scale; inr = nn <= 69
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.85, 3.1), gridspec_kw=dict(wspace=0.32, width_ratios=[1, 1.35]))
x = np.linspace(0, 1, 200); xc = 0.62; U = 0.35 + 1.6 * (x - xc) ** 2
a1.plot(x, U, color="0.35", lw=1.4); a1.axvspan(0.18, 0.48, color="#cfdcef", lw=0)
a1.text(0.33, 1.0, "range run\nby this plant", ha="center", va="top", fontsize=8, color="#1f5fa8")
a1.axvline(xc, color="0.6", lw=0.8, ls=":"); a1.text(xc + 0.02, 0.92, "quality limit\nstarts to bind", fontsize=8, va="top", color="0.35")
a1.text(0.03, 0.27, "fixed losses\nshared by\nmore ware", fontsize=8, color="0.35", va="bottom")
a1.text(0.99, 0.27, "extra fuel\nfor quality", fontsize=8, color="0.35", va="bottom", ha="right")
a1.set_xticks([]); a1.set_yticks([]); a1.set_xlim(0, 1); a1.set_ylim(0.22, 1.05)
a1.set_xlabel("Production rate"); a1.set_ylabel("Specific energy"); a1.set_title("Model-based prediction")
a2.fill_between(nn, Glo, Ghi, color="#9db8dc", alpha=0.45, lw=0)
a2.plot(nn, Gc, color="#1f5fa8", lw=1.3)
a2.axvspan(67.5, 69.5, color="#f3d9c4", lw=0, zorder=0); a2.text(67.35, 21.95, "darkening\nreported", fontsize=8, ha="right", va="bottom", color="#8a4b1f")
a2.axvline(69.5, color="0.5", lw=0.6)
a2.errorbar(R.x, R.G, yerr=[R.G - R.lo, R.hi - R.G], fmt="o", ms=4.5, color="0.2", elinewidth=1, capsize=0, zorder=3)
a2.text(69.9, 27.3, "no data\nabove 69 cars", fontsize=8, color="0.4", ha="left", va="top")
a2.set_xlim(54, 73.5); a2.set_ylim(21.8, 27.6)
a2.set_xlabel("Kiln cars per day"); a2.set_ylabel("Kiln gas per tonne (Sm³/t)"); a2.set_title("This plant: falling branch, optimum above 69 cars")
panel_letter(a1, "a", dx=-0.12); panel_letter(a2, "b", dx=-0.16)
fig.savefig(OUT / "fig10_energy_throughput_curve.png"); plt.close(fig)
