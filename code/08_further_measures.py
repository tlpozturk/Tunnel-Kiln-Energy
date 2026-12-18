"""Further measures (Section 4.7, Table 6): insulation of hot ducts and of the firing-zone roof,
and a higher-calorific lignite at the same coal mass. Inputs: thermal images and duct dimensions of the
2023 energy audit (Tables 34-35, Figs 106-109), the roof thermal image of the 2020 audit (Fig. 54),
the plant's invoice workbook (FR.15-16) and the coal analysis of 2025."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from common import DATA, OUT, GAS_MJ_PER_SM3, COAL_KCAL_PER_KG

SIG, G = 5.67e-8, 9.81
TA = 31.0            # hall air above the kiln, 2023 audit
HOURS = 8400         # operating hours per year, 2023 audit
ETA_KILN = 0.95      # kiln burners: the flue carries about 5% of the input (Section 4.1)
ETA_DRYER = 0.89     # dryer heat generators, 2023 audit
LAM, T_INS = 0.04, 0.10   # mineral wool, 10 cm
EPS_CLAD = 0.2       # new aluminium cladding

def air(T):
    return 0.0241 * (T / 273.15) ** 0.81, 1.33e-5 * (T / 273.15) ** 1.75, 0.71

def h_cyl(D, Ts, Ta):  # Churchill and Chu (1975), horizontal cylinder
    Tf = (Ts + Ta) / 2 + 273.15; k, nu, Pr = air(Tf)
    Ra = G / Tf * abs(Ts - Ta) * D ** 3 / nu ** 2 * Pr
    return (0.60 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2 * k / D

def h_plate_up(Lc, Ts, Ta):  # hot horizontal surface facing up (Lloyd and Moran 1974)
    Tf = (Ts + Ta) / 2 + 273.15; k, nu, Pr = air(Tf)
    Ra = G / Tf * abs(Ts - Ta) * Lc ** 3 / nu ** 2 * Pr
    return (0.54 * Ra ** 0.25 if Ra < 8e6 else 0.15 * Ra ** (1 / 3)) * k / Lc

def h_rad(Ts, Ta, eps):
    return eps * SIG * ((Ts + 273.15) ** 4 - (Ta + 273.15) ** 4) / (Ts - Ta)

def q_cyl(D, L, Ts, eps):
    return (h_cyl(D, Ts, TA) + h_rad(Ts, TA, eps)) * (Ts - TA) * np.pi * D * L

def q_cyl_insulated(D, L, Ti):
    D2 = D + 2 * T_INS; lo, hi = TA, Ti
    for _ in range(80):
        Ts = (lo + hi) / 2
        qin = 2 * np.pi * LAM * L * (Ti - Ts) / np.log(D2 / D)
        if qin > q_cyl(D2, L, Ts, EPS_CLAD): lo = Ts
        else: hi = Ts
    return qin

rows = []
# hot ducts on the kiln roof (2023 audit, Table 34; surface temperatures from Figs 106-109)
# drying-air duct: deformed 5 cm insulation, black jacket at 52.3, 61.6, 69.3 and 74.2 C; air inside 100 C
Tj = np.mean([52.3, 61.6, 69.3, 74.2])
rows.append(("Hot-air duct to the dryer (1.05 m, 56 m), insulation renewed", "dryer",
             q_cyl(1.15, 56, Tj, 0.90), q_cyl_insulated(1.05, 56, 100)))
rows.append(("Fan connection piece to the dryer duct (0.5 m, 1.5 m), insulated", "dryer",
             q_cyl(0.5, 1.5, 60, 0.90), q_cyl_insulated(0.5, 1.5, 60)))
rows.append(("Combustion-air duct to the burners (0.4 m, 15 m), insulated", "kiln",
             q_cyl(0.4, 15, 75, 0.90), q_cyl_insulated(0.4, 15, 75)))
Tc = np.mean([59.8, 70.3, 76.0])
rows.append(("Circulation fan ducts, 3 units (0.9 m, 2.5 m each), insulated", "kiln",
             q_cyl(0.9, 7.5, Tc, 0.90), q_cyl_insulated(0.9, 7.5, Tc)))

# firing-zone roof (25 m burner section, Section 2.2; 5.23 m outer width), surface 38.3-47.1 C in the 2020 audit (Fig. 54)
Tr = np.mean([43.8, 43.2, 38.3, 43.0, 45.3, 44.3, 47.1, 44.7, 42.3, 43.9])
L_FZ = 25.0                                     # firing zone, m
A_roof, Lc = L_FZ * (3.43 + 2 * 0.9), (L_FZ * 5.23) / (2 * (L_FZ + 5.23))
h_out = h_plate_up(Lc, Tr, TA) + h_rad(Tr, TA, 0.90)
q_now = h_out * (Tr - TA)                       # W/m2
R_roof = (900 - Tr) / q_now                     # present roof resistance, hot face about 900 C
def roof_after(T_hot=900.0):
    lo, hi = TA, T_hot
    for _ in range(80):                         # surface temperature with 10 cm wool added
        Ts = (lo + hi) / 2
        qin = (T_hot - Ts) / (R_roof + T_INS / LAM)
        qout = (h_plate_up(Lc, Ts, TA) + h_rad(Ts, TA, EPS_CLAD)) * (Ts - TA)
        if qin > qout: lo = Ts
        else: hi = Ts
    return qin
rows.append(("Firing-zone roof (25 m x 5.2 m), 10 cm mineral wool added", "kiln",
             q_now * A_roof, roof_after() * A_roof))

fr = pd.read_excel(DATA / "FR15-16_energy_report.xlsx", sheet_name="TL TON", header=None)
yr = fr.iloc[2:8, 20:34]; yr.columns = range(yr.shape[1]); y26 = yr[yr[0] == 2026].iloc[0]; y25 = yr[yr[0] == 2025].iloc[0]
GAS_TL = y26[3] / y26[2]; COAL_TL_KG = y26[9] / (y26[8] * 1000)
gas_total_2025 = y25[2]

T6 = []
for name, side, q0, q1 in rows:
    eta = ETA_KILN if side == "kiln" else ETA_DRYER
    mwh = (q0 - q1) * HOURS / 1e6
    sm3 = (q0 - q1) * HOURS * 3600 / (GAS_MJ_PER_SM3 * 1e6 * eta)
    T6.append((name, side, round(q0 / 1000, 1), round(q1 / 1000, 1), round(mwh), round(sm3, -2), round(sm3 * GAS_TL / 1e6, 2)))
T6 = pd.DataFrame(T6, columns=["measure", "gas_saved_in", "loss_now_kW", "loss_after_kW", "heat_saved_MWh_yr", "gas_saved_Sm3_yr", "saving_MTL_yr"])

# higher-calorific lignite at the same coal mass (energy balance, upper bound)
coal_t_2025 = y25[8]; t_2025 = y25[1]
for kcal in (5500, 6000):
    dE = coal_t_2025 * 1000 * (kcal - COAL_KCAL_PER_KG) * 4.1868 / 1000          # MJ per year
    sm3 = dE / GAS_MJ_PER_SM3
    T6.loc[len(T6)] = (f"Lignite of {kcal} kcal/kg instead of {COAL_KCAL_PER_KG:.0f} kcal/kg, same mass", "kiln",
                       np.nan, np.nan, round(dE / 3600), round(sm3, -2), round(sm3 * GAS_TL / 1e6, 2))
    print(f"lignite {kcal}: {sm3 / t_2025:.2f} Sm3/t, {100 * sm3 / t_2025 / 24.4:.1f}% of kiln gas per tonne; "
          f"break-even coal price {COAL_TL_KG + (kcal - COAL_KCAL_PER_KG) * 4.1868e-3 / GAS_MJ_PER_SM3 * GAS_TL:.2f} TL/kg")

pd.set_option("display.width", 220)
print(T6.to_string(index=False))
print(f"prices 2026 (invoices): gas {GAS_TL:.2f} TL/Sm3, lignite {COAL_TL_KG:.2f} TL/kg; "
      f"per MJ: gas {GAS_TL / GAS_MJ_PER_SM3:.3f}, lignite {COAL_TL_KG / (COAL_KCAL_PER_KG * 4.1868e-3):.3f} TL/MJ")
print(f"2025: plant gas {gas_total_2025:,.0f} Sm3, output {t_2025:,.0f} t, coal {coal_t_2025:,.0f} t ({1000 * coal_t_2025 / t_2025:.1f} kg/t)")
ins = T6.iloc[:5]
print(f"insulation total: {ins.gas_saved_Sm3_yr.sum():,.0f} Sm3/yr = {100 * ins.gas_saved_Sm3_yr.sum() / gas_total_2025:.1f}% of 2025 plant gas, "
      f"{ins.saving_MTL_yr.sum():.2f} MTL/yr; kiln side {ins[ins.gas_saved_in == 'kiln'].gas_saved_Sm3_yr.sum():,.0f}, dryer side {ins[ins.gas_saved_in == 'dryer'].gas_saved_Sm3_yr.sum():,.0f}")
print(f"roof: surface {Tr:.1f} C, {q_now:.0f} W/m2 now, area {A_roof:.0f} m2, R_present {R_roof:.2f} m2K/W; duct jacket {Tj:.1f} C; circulation {Tc:.1f} C")
T6.to_csv(OUT / "table6_further_measures.csv", index=False)
