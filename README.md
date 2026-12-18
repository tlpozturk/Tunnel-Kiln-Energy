# Operational determinants of specific energy consumption in an industrial tunnel kiln: code

## Contents

- `code/`: Python scripts that reproduce every number, table and figure of the paper.
- `data/`: the plant data used.
- `output/`: tables and figures written by the scripts (already run once; re-running overwrites them).

## Running

Requirements: Python 3.9 or newer (tested with 3.13) and the packages in `requirements.txt`.

Install the packages once (this step needs internet):

```
pip install -r requirements.txt
```

After that everything runs offline. To run all analyses in order (about 20 s):

```
cd code
python run_all.py
```

or run a single script, for example `python 01_elasticity.py`.

### Where the scripts look for the data

`code/common.py` chooses the package folder (the one that holds `code/`, `data/` and `output/`) in this order:

1. the environment variable `KILN_ROOT`, if it is set;
2. the author's folder `C:\Users\talip\Downloads\tunnel_kiln_energy` (or `C:\Users\talip\Downloads` itself), if it holds `data/daily_2017_2026.csv`;
3. otherwise the folder one level above `code/`, so the package works wherever it is unpacked.

Each script prints the folders it uses on its first line. If no data are found, the script stops with a message.

### Data on GitHub

The plant data are confidential and are not part of the public repository (`.gitignore` excludes `data/` and `output/`). The scripts therefore need the data set, which is available from the author on reasonable request.

Each script can be run on its own and prints the numbers it computes.

| Script | Paper section | Writes |
|---|---|---|
| `01_elasticity.py` | 3.1–3.3, Table 3, year-by-year elasticity | Fig. 3, Fig. 4, `table3_elasticities.csv` |
| `02_car_rate_strength.py` | 3.5, 3.6 (strength), 3.8, 4.2 | Fig. 5, 6, 7, 10, `car_rate_groups.csv` |
| `03_top_row.py` | 2.8, 3.7 (top row, placebo dates) | Fig. 8 |
| `04_heat_balance_yearly.py` | 2.9, 4.1, 4.5 (heat balance, invoice check) | Fig. 9 |
| `05_quality.py` | 2.6, 3.6, 4.4 (water absorption, colour) | Fig. 11 |
| `06_setting_height.py` | 4.3, Table 5 | `table5_setting_height.csv` |
| `08_further_measures.py` | 2.9, 4.6, Table 6 (duct and roof insulation, lignite of higher calorific value) | `table6_further_measures.csv` |
| `07_kiln_schematics.py` (uses `kiln_drawing.py`) | 2.1 | Fig. 1, Fig. 2 |
| `run_all.py` | all | runs the eight scripts above in order |

`common.py` holds the paths, conversion factors (gas 8,250 kcal/Sm³, lignite 4,829 kcal/kg net as received from the 2025 laboratory analysis (set COAL_KCAL=3000 for the plant's former reporting coefficient), 6.3 t per car), data loading and figure style.

## Data

| File | Content |
|---|---|
| `daily_2017_2026.csv` | Daily records, 2017-04 to 2026-12: natural gas (total, dryer, kiln, Sm³), electricity (kWh), admixed coal (kg), cars per day, units, catalogue and weighed output (t), main product, number of products. Analyses use days with 200–520 t catalogue output (2,626 days). |
| `strength_tests_linked.csv` | 230 first-product compressive-strength tests of the 13.5 block (three specimens each), with firing mass loss, linked to the car rate of the firing date. |
| `production_reports/` | Monthly production reports 2024–2026, one sheet per day; used to identify top-row days. |
| `FR15-16_energy_report.xlsx` | Yearly and monthly invoiced energy, production and coal, 2021–2026. |
| `water_absorption_plant_2023.xlsx` | Plant water-absorption tests, March 2023 (normal and coal-free body). |
| `water_absorption_TSE_2023.pdf` | External water-absorption report (TS EN 772-21). |
| `water_absorption_66_69cars.csv` | Water absorption, five specimens each at 66 and 69 cars (transcribed from the plant tables in `images/`). |
| `audits/` | Text extracted from the 2020 and 2023 energy audits (flue flow, temperature, O₂). |
| `images/` | Wall photograph used for the colour measurement, CAD setting drawings of all products, water-absorption tables. |

The firm is not named in the paper. Do not publish the `data/` folder without the plant operator's permission.
