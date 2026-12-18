"""Setting height by product from the plant's CAD drawings (Table 5).

The front view of each drawing (right part of the screenshot) shows the stack and the car.
Stack height in pixels is scaled by the car width in the same image and calibrated on the
20 large block (174-175 cm). Checked against the two drawings that carry a height dimension
(14.5 interlocking about 177 cm, 14.5 flat about 191 cm). Clear height above the deck: 193 cm.
The 14.5 interlocking header block is left out: its added top row is drawn floating above the stack.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from PIL import Image
from common import OUT, DATA

PRODUCTS = {"8.5 block": 10, "10 block": 10, "13.5 block": 10, "19 block": 10, "24 block": 10, "load-bearing block": 10,
            "14.5 interlocking": 7, "24 flat": 8, "14.5 flat": 13, "19 interlocking": 7, "19 interlocking header": 13,
            "24 interlocking": 7, "24 interlocking header": 14, "10 large block": 7, "15 large block": 7, "20 large block": 7}
CLEAR = 193.0
res = {}
for name in PRODUCTS:
    a = np.asarray(Image.open(DATA / "images" / f"setting_{name.replace(' ', '_').replace('-', '_')}.png").convert("RGB")).astype(int)
    H, W, _ = a.shape; x0 = int(W * 0.62)
    yel = ((a[..., 0] > 150) & (a[..., 1] > 150) & (a[..., 2] < 120))[:, x0:]
    org = ((a[..., 0] > 170) & (a[..., 1] > 50) & (a[..., 1] < 150) & (a[..., 2] < 90))[:, x0:]
    rows = yel.sum(1); r = np.nonzero(rows > rows.max() * 0.25)[0]
    oc = np.nonzero(org.sum(0) > 2)[0]
    res[name] = (r.max() - r.min()) / (oc.max() - oc.min())
cal = 173.6 / res["20 large block"]
T = pd.DataFrame([(n, PRODUCTS[n], round(res[n] * cal)) for n in PRODUCTS], columns=["product", "layers", "setting_height_cm"])
T["gap_cm"] = CLEAR - T.setting_height_cm; T["H_r"] = (T.setting_height_cm / CLEAR).round(2)
T = T.sort_values("gap_cm"); print(T.to_string(index=False)); T.to_csv(OUT / "table5_setting_height.csv", index=False)
