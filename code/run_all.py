"""Run every analysis script in order (works offline once the packages are installed).

Usage (from any folder):  python run_all.py
"""
import subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = ["01_elasticity.py", "02_car_rate_strength.py", "03_top_row.py", "04_heat_balance_yearly.py",
           "05_quality.py", "06_setting_height.py", "07_kiln_schematics.py", "08_further_measures.py"]

failed = []
for s in SCRIPTS:
    t0 = time.time()
    print(f"\n===== {s} =====", flush=True)
    r = subprocess.run([sys.executable, str(HERE / s)], cwd=str(HERE))
    print(f"----- {s}: {'OK' if r.returncode == 0 else 'FAILED'} ({time.time() - t0:.0f} s)", flush=True)
    if r.returncode:
        failed.append(s)
print("\nAll scripts finished." if not failed else f"\nFailed: {', '.join(failed)}")
sys.exit(1 if failed else 0)
