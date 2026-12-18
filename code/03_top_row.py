"""Setting height: the top row (Sections 2.8 and 3.7) and Fig. 8.

The plant's monthly production reports (one sheet per day) list the units of every product fired.
A day is flagged 'top row' when small quantities (< 3,000 units) of 10, 8.5 or 13.5 blocks appear
beside the 19 or 14.5 interlocking block or the 20 large block. Such days occur only from 22 Jan 2026.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import os, calendar, warnings
import numpy as np, pandas as pd, statsmodels.formula.api as smf
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.lines import Line2D
from common import load_daily, style, panel_letter, pct, OUT, DATA
warnings.filterwarnings("ignore")

MONTHS = {"OCAK": 1, "ŞUBAT": 2, "MART": 3, "NİSAN": 4, "MAYIS": 5, "HAZİRAN": 6, "TEMMUZ": 7, "AĞUSTOS": 8,
          "EYLÜL": 9, "EKİM": 10, "KASIM": 11, "ARALIK": 12}
rows = []
for yr in (2024, 2025, 2026):
    base = DATA / "production_reports" / f"İŞLETME RAPORU {yr}"
    for fn in sorted(os.listdir(base)):
        mo = [v for k, v in MONTHS.items() if k in fn.upper()]
        if not mo or "BOŞ" in fn.upper() or not fn.endswith(".xls"): continue
        xx = pd.ExcelFile(base / fn)
        for sh_name in xx.sheet_names:
            if not sh_name.strip().isdigit() or int(sh_name) > calendar.monthrange(yr, mo[0])[1]: continue
            sh = xx.parse(sh_name, header=None)
            rr = [i for i in range(min(12, len(sh))) if isinstance(sh.iat[i, 1], str) and sh.iat[i, 1].strip().upper().startswith("ÜRETİM")]
            if not rr: continue
            r = rr[0]; prods = {}
            for c in range(2, sh.shape[1]):
                nm, v = sh.iat[r, c], sh.iat[r + 1, c]
                if isinstance(nm, str) and "TON" not in nm.upper() and pd.notna(v):
                    try: prods[nm.strip()] = float(v)
                    except (TypeError, ValueError): pass
            rows.append(dict(date=pd.Timestamp(yr, mo[0], int(sh_name)), prods=prods))
P = pd.DataFrame(rows).set_index("date").sort_index()
FILL = {"10 BLOK", "8,5 BLOK", "13,5 BLOK"}
P["has_filler"] = P.prods.apply(lambda p: any(0 < v < 3000 and k in FILL for k, v in p.items()))
P["filler_units"] = P.prods.apply(lambda p: sum(v for k, v in p.items() if 0 < v < 3000 and k in FILL))

d = load_daily()
x = d.loc["2024-01-01":].join(P[["has_filler", "filler_units"]], how="inner").copy()
x["grp"] = np.where(x.main_product.isin(["19 GECMELI", "14.5 GECMELI"]), "interlocking",
                    np.where(x.main_product == "20 BLOK BUYUK", "20 large block", "other"))
x["topped"] = ((x.grp != "other") & x.has_filler).astype(int)
x["lg"] = np.log(x.gpt); x["lP"] = np.log(x.output_t_catalogue); x["treat"] = (x.grp != "other").astype(int)
print("days:", len(x), "topped days:", x.topped.sum(), "first:", x[x.topped == 1].index.min().date())
HAC = dict(cov_type="HAC", cov_kwds={"maxlags": 7})
def est(df, f, k):
    m = smf.ols(f, df).fit(**HAC); lo, hi = m.conf_int().loc[k]; return pct(m.params[k]), pct(lo), pct(hi)
base = "lg ~ {} + C(product) + C(year) + lP + s1 + c1"
res = {}
res["All three"] = (*est(x, base.format("topped"), "topped"), int(x.topped.sum()))
for gname, lab in (("interlocking", "Interlocking"), ("20 large block", "20 large block")):
    x["t_g"] = x.topped * (x.grp == gname); x["t_o"] = x.topped * (x.grp != gname)
    res[lab] = (*est(x, base.format("t_g + t_o"), "t_g"), int(x.t_g.sum()))
for k, v in res.items(): print(f"{k}: {v[0]:.1f}% ({v[1]:.1f} to {v[2]:.1f}), n = {v[3]}")
print("with car rate: %.1f%% (%.1f to %.1f)" % est(x, "lg ~ topped + cars + C(product) + C(year) + lP + s1 + c1", "topped"))
print("2025-2026 only: %.1f%% (%.1f to %.1f)" % est(x[x.year >= 2025], base.format("topped"), "topped"))
pre = x[x.index < "2026-01-22"].copy()
for fake in ["2024-07-01", "2025-01-22", "2025-07-01"]:
    pre["fk"] = ((pre.treat == 1) & (pre.index >= fake)).astype(int)
    print("placebo", fake, "%.1f%% (%.1f to %.1f)" % est(pre, base.format("fk"), "fk"), int(pre.fk.sum()), "days")
t = x[x.topped == 1]; print("filler units per car (median):", round((t.filler_units / t.cars).median(), 1))
gpt_ctrl = x[(x.grp != "other") & (x.topped == 0)].gpt.median()
print(f"6.4% of {gpt_ctrl:.1f} Sm3/t = {0.064*gpt_ctrl:.2f} Sm3/t")
print("H_r 20 large block: 175/193 = %.2f -> 188/193 = %.2f" % (175 / 193, 188 / 193))

# ---- Fig. 8
style((8, 7, 7)); C0, C1 = "0.55", "#c8551b"
x["ym"] = x.index.to_period("M"); ctrl = x[x.grp == "other"].groupby("ym").gpt.median(); x["dev"] = 100 * (x.gpt / x.ym.map(ctrl) - 1)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.85, 3.1), gridspec_kw=dict(width_ratios=[2.3, 1], wspace=0.38))
for gname, mk in (("interlocking", "o"), ("20 large block", "s")):
    y = x[x.grp == gname]
    for tp, col in ((0, C0), (1, C1)):
        z = y[y.topped == tp]
        a1.plot(z.index, z.dev, mk, ms=3.6, color=col, mfc=col if gname == "interlocking" else "white", mec=col, mew=0.8, ls="none")
a1.axhline(0, color="0.3", lw=0.6); a1.axvline(pd.Timestamp("2026-01-22"), color="0.3", lw=0.7, ls=(0, (4, 3)))
a1.text(pd.Timestamp("2026-02-05"), 31, "top row\nintroduced", ha="left", va="top", fontsize=8, color="0.25")
a1.set_ylabel("Kiln gas per tonne vs. other\nproducts, same month (%)")
a1.xaxis.set_major_locator(mdates.YearLocator()); a1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
a1.set_ylim(-15, 32); a1.set_xlim(pd.Timestamp("2023-12-01"), pd.Timestamp("2026-12-31"))
h = [Line2D([], [], marker="o", ls="none", color=C0, ms=4), Line2D([], [], marker="o", ls="none", color=C1, ms=4),
     Line2D([], [], marker="o", ls="none", color="0.3", ms=4), Line2D([], [], marker="s", ls="none", mfc="white", mec="0.3", ms=4)]
a1.legend(h, ["without top row", "with top row", "interlocking", "20 large block"], loc="lower left", fontsize=8, ncol=2, columnspacing=0.8, handletextpad=0.2)
a1.set_title("Interlocking and 20 large block days, 2024–2026")
names = list(res)[::-1]; yv = np.arange(len(names))
for yi, nm in zip(yv, names):
    e, lo, hi, n = res[nm]; a2.plot([lo, hi], [yi, yi], color=C1, lw=1.2); a2.plot(e, yi, "o", color=C1, ms=5)
    a2.text(e, yi + 0.18, f"{e:.1f}%".replace("-", "−") + f" (n = {n})", ha="center", va="bottom", fontsize=8)
a2.axvline(0, color="0.3", lw=0.6); a2.set_yticks(yv); a2.set_yticklabels(names); a2.set_xlim(-12, 4); a2.set_ylim(-0.5, len(names) - 0.3)
a2.set_xlabel("Change in kiln gas per tonne (%)"); a2.set_title("Effect of the top row")
panel_letter(a1, "a", dx=-0.17); panel_letter(a2, "b", dx=-0.66)
fig.savefig(OUT / "fig08_top_row.png"); plt.close(fig)
