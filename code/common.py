"""Shared paths, data loading and figure style for all scripts.

Run every script from any folder: paths are resolved from this file.
Requires Python 3.9+, numpy, pandas, scipy, statsmodels, matplotlib, xlrd (for .xls),
openpyxl, scikit-image and Pillow.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

# Where the package lives (the folder that holds code/, data/ and output/).
# 1) The environment variable KILN_ROOT, if set, wins.
# 2) Otherwise the author's own Windows folder is used when it exists and holds the data.
# 3) Otherwise the folder one level above this file (works wherever the package is unpacked).
import os as _os
_AUTHOR_DIR = Path(r"C:\Users\talip\Downloads\tunnel_kiln_energy")


def _find_root():
    if _os.environ.get("KILN_ROOT"):
        return Path(_os.environ["KILN_ROOT"]).expanduser().resolve()
    for cand in (_AUTHOR_DIR, Path(r"C:\Users\talip\Downloads")):
        try:
            if (cand / "data" / "daily_2017_2026.csv").is_file():
                return cand
        except OSError:
            pass
    return Path(__file__).resolve().parent.parent


ROOT = _find_root()
DATA = ROOT / "data"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
if not (DATA / "daily_2017_2026.csv").is_file():
    raise SystemExit(f"Data not found in {DATA}. Put the data/ folder next to code/, "
                     f"or set the environment variable KILN_ROOT to the package folder.")
print(f"[paths] data: {DATA}   output: {OUT}")

FIG_W = 6.85             # 174 mm, full page width of the journal
T_PER_CAR = 6.3          # catalogue tonnes per car, 13.5 block (2,100 blocks x 3 kg)
CARS_IN_KILN = 33        # cars inside the 93 m kiln
GAS_MJ_PER_SM3 = 34.5    # 8,250 kcal/Sm3 (plant conversion factor)
import os as _os
COAL_KCAL_PER_KG = float(_os.environ.get("COAL_KCAL", 4829))  # lignite, net calorific value as received (lab report 2025/0808)
COAL_MJ_PER_KG = COAL_KCAL_PER_KG * 4.1868 / 1000
CO2_KG_PER_SM3 = 56.1e-3 * GAS_MJ_PER_SM3   # IPCC default 56.1 t CO2/TJ


def style(sizes=(8, 7, 7)):
    """Base, annotation and tick font sizes; open frame; 400 dpi tight saving."""
    b, m, s = sizes
    b, m, s = max(b, 9), max(m, 8), max(s, 8)        # journal: lettering roughly 8-12 pt
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": b, "axes.titlesize": b, "axes.labelsize": b,
        "legend.fontsize": m, "xtick.labelsize": s, "ytick.labelsize": s,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "axes.titleweight": "normal",
        "legend.frameon": False, "xtick.direction": "out", "ytick.direction": "out",
        "savefig.dpi": 600, "savefig.bbox": "tight", "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def panel_letter(ax, letter, dx=-0.18, dy=1.02, **_):
    ax.text(dx, dy, letter, transform=ax.transAxes, fontweight="bold",
            fontsize=mpl.rcParams["font.size"] + 1, va="bottom", ha="left")


def load_daily(all_days=False):
    """Daily plant records 2017-2026 (automated era).

    Returns days with catalogue output between 200 and 520 t (2,626 days) unless all_days.
    Adds gas per tonne, year and an annual harmonic.
    """
    g = pd.read_csv(DATA / "daily_2017_2026.csv", parse_dates=["date"], index_col="date")
    d = g if all_days else g[(g.output_t_catalogue > 200) & (g.output_t_catalogue < 520)].copy()
    d = d.copy()
    d["gpt"] = d.gas_kiln_sm3 / d.output_t_catalogue
    d["year"] = d.index.year
    doy = d.index.dayofyear
    d["s1"] = np.sin(2 * np.pi * doy / 365.25)
    d["c1"] = np.cos(2 * np.pi * doy / 365.25)
    d["product"] = d.main_product.fillna("NA").astype(str)
    return d


def single_product_135(d):
    """Single-product days of the 13.5 block at 55-69 cars (1,411 days)."""
    return d[(d.n_products == 1) & (d.main_product == "13.5 BLOK") & (d.cars >= 55) & (d.cars <= 69)].copy()


def car_group(v):
    return "55-59" if v <= 59 else "60-62" if v <= 62 else "63-64" if v <= 64 else str(int(v))


GROUP_X = {"55-59": 57, "60-62": 61, "63-64": 63.5, "65": 65, "66": 66, "67": 67, "68": 68, "69": 69}


def pct(b):
    return 100 * (np.exp(b) - 1)


# Journal figure files: with SUBMISSION_FIGS=1 every figNN_*.png is also written as FigN.tif
# (LZW, 1200 dpi for line art, 600 dpi for the photograph in Fig. 11), as Energy Efficiency asks.
import os as _os
if _os.environ.get("SUBMISSION_FIGS"):
    from matplotlib.figure import Figure as _Fig
    _orig_save = _Fig.savefig
    def _save(self, fname, *a, **k):
        _orig_save(self, fname, *a, **k)
        name = Path(str(fname)).name
        if name.startswith("fig") and name[3:5].isdigit():
            n = int(name[3:5]); d = OUT / "submission"; d.mkdir(exist_ok=True)
            _orig_save(self, d / f"Fig{n}.tif", dpi=600 if n == 11 else 1200, format="tiff",
                       pil_kwargs={"compression": "tiff_lzw"})
    _Fig.savefig = _save
