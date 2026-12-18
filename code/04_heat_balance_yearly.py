"""Partial heat balance (Section 2.9, 4.1), its sensitivity, Fig. 9, and the yearly invoice check (Section 4.5)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from common import load_daily, style, OUT, DATA, GAS_MJ_PER_SM3, COAL_MJ_PER_KG

d = load_daily()
gas = d.gpt.median() * GAS_MJ_PER_SM3 / 1000                       # MJ per kg of product
cd = d[(d.coal_kg > 0) & (d.year >= 2021)]
coal = (cd.coal_kg / cd.output_t_catalogue).median() * COAL_MJ_PER_KG / 1000
# flue sensible heat, 2020 audit: 11,750 m3/h at 107 C; density at 107 C ~ 1.293*273/380; cp 1.05 kJ/(kg K); ref 20 C
rho = 1.293 * 273.15 / (273.15 + 107)
flue = 11750 * 24 * rho * 1.05 * (107 - 20) / 1000 / (415.8 * 1000)   # MJ per kg at median output 415.8 t/day
rx = 0.32                                                           # Ferrer et al. (2015), brick body (range 0.30-0.44)
rem = gas + coal - rx - flue
print(f"gas {gas:.2f}, coal {coal:.2f}, input {gas+coal:.2f}; reactions {rx:.2f}; flue {flue:.3f}; remainder {rem:.2f} MJ/kg ({100*rem/(gas+coal):.0f}%)")
lo = gas + coal - 0.44 - 1.5 * flue; hi = gas + coal - 0.30 - 0.5 * flue
print(f"sensitivity (reaction 0.30-0.44, flue +-50%): remainder {lo:.2f}-{hi:.2f} MJ/kg, {100*lo/(gas+coal):.0f}-{100*hi/(gas+coal):.0f}% of input")

# Fig. 9 (rounded values as in the text)
style((8, 7, 7))
g_, c_, r_, f_ = round(gas, 2), round(coal, 2), rx, round(flue, 2); m_ = round(rem, 2)
fig, ax = plt.subplots(figsize=(4.5, 2.75))
ax.barh(1, g_, height=0.55, color="#1f5fa8"); ax.barh(1, c_, left=g_, height=0.55, color="#8b5a2b")
ax.text(g_ / 2, 1, f"Natural gas\n{g_:.2f}", ha="center", va="center", color="white", fontsize=8)
ax.text(g_ + c_ / 2, 1, f"Admixed coal\n{c_:.2f}", ha="center", va="center", color="white", fontsize=8)
ax.barh(0, r_, height=0.55, color="#7a3e9d"); ax.barh(0, f_, left=r_, height=0.55, color="#8c8c8c"); ax.barh(0, m_, left=r_ + f_, height=0.55, color="#dcd3c8")
ax.text(r_ / 2, 0, f"{r_:.2f}", ha="center", va="center", color="white", fontsize=8)
ax.text(r_ + f_ + m_ / 2, 0, f"{m_:.2f}", ha="center", va="center", color="black", fontsize=8)
ax.text(0.02, -0.5, "clay\nreactions", color="#7a3e9d", fontsize=8, va="center")
ax.text(r_ + f_ / 2, -0.42, f"flue\n{f_:.2f}", color="#555555", fontsize=8, ha="center", va="center")
ax.text(r_ + f_ + 0.03, -0.5, "remainder: walls, roof, cars,\ncooling air, leakage", fontsize=8, va="center")
ax.set_yticks([0, 1]); ax.set_yticklabels(["Heat use", "Heat input"]); ax.set_ylim(-0.85, 1.45); ax.set_xlim(0, g_ + c_ + 0.08)
ax.set_xlabel("MJ per kg of product"); ax.set_title("Most kiln heat goes to time-dependent losses")
fig.savefig(OUT / "fig09_heat_balance.png"); plt.close(fig)

# yearly invoice totals (FR.15-16): kiln gas and coal per tonne, total energy per kg
fr = pd.read_excel(DATA / "FR15-16_energy_report.xlsx", sheet_name="Enerji Tüketimleri", header=None)
y = fr.iloc[2:8, [0, 1, 2, 7]].copy(); y.columns = ["year", "t", "coal_t", "kiln_sm3"]; y = y.astype(float)
y["coal_kg_t"] = y.coal_t * 1000 / y.t; y["gas_sm3_t"] = y.kiln_sm3 / y.t
y["MJ_per_kg"] = (y.gas_sm3_t * GAS_MJ_PER_SM3 + y.coal_kg_t * COAL_MJ_PER_KG) / 1000
print(y.round(2).to_string(index=False))
