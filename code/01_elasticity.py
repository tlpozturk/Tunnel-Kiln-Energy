"""Table 3, year-by-year elasticity, Fig. 3 and Fig. 4.

Elasticity of daily energy use to daily output: Huber M-estimator of log(use) on log(output)
with year, product and annual-harmonic effects; least squares with Newey-West (7 lags) as a check.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from common import load_daily, style, panel_letter, OUT

d = load_daily()
d["lP"] = np.log(d.output_t_catalogue)
print("days:", len(d))

rows = []
for col, label, sub in [("gas_kiln_sm3", "Kiln gas", d), ("gas_dryer_sm3", "Dryer gas", d),
                        ("electricity_kwh", "Electricity", d),
                        ("coal_kg", "Admixed coal (2021-2026)", d[d.year >= 2021])]:
    s = sub[sub[col] > 0].copy()
    s["ly"] = np.log(s[col])
    f = "ly ~ lP + C(year) + C(product) + s1 + c1"
    h = smf.rlm(f, s, M=sm.robust.norms.HuberT()).fit()
    o = smf.ols(f, s).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    rows.append(dict(quantity=label, days=len(s), median_per_t=round((s[col] / s.output_t_catalogue).median(), 2),
                     huber=round(h.params.lP, 2), huber_lo=round(h.conf_int().loc["lP", 0], 2), huber_hi=round(h.conf_int().loc["lP", 1], 2),
                     ols=round(o.params.lP, 2), ols_lo=round(o.conf_int().loc["lP", 0], 2), ols_hi=round(o.conf_int().loc["lP", 1], 2)))
T3 = pd.DataFrame(rows); print(T3.to_string(index=False)); T3.to_csv(OUT / "table3_elasticities.csv", index=False)

# year-by-year kiln-gas elasticity
yr = []
for y, s in d.groupby("year"):
    s = s.copy(); s["ly"] = np.log(s.gas_kiln_sm3)
    h = smf.rlm("ly ~ lP + C(product) + s1 + c1", s, M=sm.robust.norms.HuberT()).fit()
    yr.append((y, round(h.params.lP, 2), *h.conf_int().loc["lP"].round(2)))
print(pd.DataFrame(yr, columns=["year", "elasticity", "lo", "hi"]).to_string(index=False))

# fixed and output-dependent kiln gas (Section 3.2)
s = d.copy(); s["ly"] = np.log(s.gas_kiln_sm3)
beta = smf.rlm("ly ~ lP + C(year) + C(product) + s1 + c1", s, M=sm.robust.norms.HuberT()).fit().params.lP
P0 = 415.8; E0 = s.gpt.median() * P0
a_fix = (1 - beta) * E0; b_lin = beta * E0 / P0
print(f"beta {beta:.3f}; fixed part {a_fix:,.0f} Sm3/day; marginal {b_lin:.1f} Sm3/t")

# ---- Fig. 3: use per tonne by year and by daily output
style((9, 8, 7))
D2 = d.rename(columns={"output_t_catalogue": "t"})
qty = [("gas_kiln_sm3", "Kiln gas (Sm³/t)", "#1f5fa8", T3.huber[0]), ("gas_dryer_sm3", "Dryer gas (Sm³/t)", "#4c9a8b", T3.huber[1]),
       ("electricity_kwh", "Electricity (kWh/t)", "#7a3e9d", T3.huber[2]), ("coal_kg", "Admixed coal (kg/t)", "#8a5a2b", T3.huber[3])]
binsE = [200, 350, 375, 400, 415, 425, 440, 470]
fig, axs = plt.subplots(2, 4, figsize=(6.85, 4.2), gridspec_kw=dict(wspace=0.55, hspace=0.6))
for j, (c_, lab, col, el) in enumerate(qty):
    s2 = D2[D2[c_].notna() & (D2[c_] > 0)].copy(); s2["pt"] = s2[c_] / s2.t
    Y = s2.groupby("year").pt.median(); axs[0, j].plot(Y.index, Y.values, "o-", color=col, ms=3, lw=1.2)
    axs[0, j].set_title(lab, fontsize=8); axs[0, j].set_xticks([2017, 2020, 2023, 2026]); axs[0, j].tick_params(axis="x", labelsize=7)
    s2["rel"] = 100 * (s2.pt / s2.groupby("year").pt.transform("median") - 1); s2["b"] = pd.cut(s2.t, binsE)
    qq = s2.groupby("b", observed=True).agg(t=("t", "median"), m=("rel", "median"), q1=("rel", lambda v: v.quantile(.25)),
                                            q3=("rel", lambda v: v.quantile(.75)), n=("rel", "size")).reset_index(); qq = qq[qq.n >= 20]
    axs[1, j].errorbar(qq.t, qq.m, yerr=[qq.m - qq.q1, qq.q3 - qq.m], fmt="o", ms=3, color=col, elinewidth=0.9, capsize=0)
    axs[1, j].axhline(0, color="0.75", lw=0.8); axs[1, j].set_xlabel("Output (t/day)"); axs[1, j].set_xticks([300, 400])
    axs[1, j].set_title(f"ε = {el:.2f}" + (" (2021–26)" if c_ == "coal_kg" else ""), fontsize=8, color=col)
axs[0, 0].set_ylabel("Yearly median"); axs[1, 0].set_ylabel("vs year median (%)")
panel_letter(axs[0, 0], "a", dx=-0.5); panel_letter(axs[1, 0], "b", dx=-0.5)
fig.savefig(OUT / "fig03_energy_per_tonne.png"); plt.close(fig)

# ---- Fig. 4: fixed and output-dependent kiln gas
bins = [200, 350, 375, 400, 415, 425, 440, 470]; s["b"] = pd.cut(s.output_t_catalogue, bins)
q = s.groupby("b", observed=True).agg(t=("output_t_catalogue", "median"), G=("gpt", "median"), n=("gpt", "size"),
                                      q1=("gpt", lambda v: v.quantile(.25)), q3=("gpt", lambda v: v.quantile(.75))).reset_index(); q = q[q.n >= 20]
P = np.linspace(260, 465, 100); E = E0 * (P / P0) ** beta
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.85, 3.0), gridspec_kw=dict(wspace=0.35))
a1.fill_between(P, 0, a_fix, color="#d9d4c7", lw=0); a1.fill_between(P, a_fix, a_fix + b_lin * P, color="#9db8dc", lw=0)
a1.plot(P, E, color="#1f5fa8", lw=1.4)
a1.text(360, a_fix / 2, f"output-independent ≈ {a_fix:,.0f} Sm³/day", fontsize=8, ha="center", va="center")
a1.text(360, a_fix + b_lin * 360 / 2, f"≈ {b_lin:.1f} Sm³ per extra tonne", fontsize=8, ha="center", va="center")
a1.set_xlim(260, 465); a1.set_ylim(0, 12000); a1.set_xlabel("Daily output (catalogue t)"); a1.set_ylabel("Kiln gas (Sm³/day)")
a1.set_title("About half of daily kiln gas is fixed")
a2.errorbar(q.t, q.G, yerr=[q.G - q.q1, q.q3 - q.G], fmt="o", ms=4, color="#1f5fa8", elinewidth=1, capsize=0)
a2.plot(P, E / P, color="0.4", lw=1, ls="--"); a2.text(445, (E / P)[-1] - 0.75, f"fitted, elasticity {beta:.2f}", fontsize=8, color="0.35", ha="right", va="top")
a2.set_xlabel("Daily output (catalogue t)"); a2.set_ylabel("Kiln gas per tonne (Sm³/t)"); a2.set_xlim(260, 465); a2.set_ylim(21, 31.5)
a2.set_title("So gas per tonne falls with output")
a2.text(0.97, 0.95, f"n = {len(s):,} days, 2017–2026", transform=a2.transAxes, ha="right", va="top", fontsize=8, color="0.35")
panel_letter(a1, "a", dx=-0.2); panel_letter(a2, "b", dx=-0.2)
fig.savefig(OUT / "fig04_fixed_variable_gas.png"); plt.close(fig)
