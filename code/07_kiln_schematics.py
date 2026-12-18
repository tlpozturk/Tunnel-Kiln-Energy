"""Fig. 1 (kiln plan, longitudinal section, firing curve) and Fig. 2 (kiln car).

Redrawn after the plant's AutoCAD kiln and car drawings and the control-panel thermocouple readings.
kiln_drawing.py draws all five panels; each figure keeps its own panels.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pathlib import Path
from common import OUT
SRC = (Path(__file__).parent / "kiln_drawing.py").read_text(encoding="utf-8")
def letters(f): return {t.get_text(): t for t in f.texts if t.get_text() in "abcde" and len(t.get_text()) == 1}
ns = {}; exec(SRC, ns); fig = ns["fig"]
for a_ in (ns["ac"], ns["af"]): a_.remove()
L_ = letters(fig); L_["d"].remove(); L_["e"].remove()
fig.savefig(OUT / "fig01_kiln_schematic.png"); ns["plt"].close(fig)
ns = {}; exec(SRC, ns); fig = ns["fig"]
for a_ in (ns["ap"], ns["asx"], ns["at"]): a_.remove()
L_ = letters(fig)
for k in "abc": L_[k].remove()
L_["d"].set_text("a"); L_["e"].set_text("b")
fig.savefig(OUT / "fig02_kiln_car.png"); ns["plt"].close(fig)
