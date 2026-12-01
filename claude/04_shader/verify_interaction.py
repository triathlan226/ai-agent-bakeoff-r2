# -*- coding: utf-8 -*-
"""驗證互動：滑鼠左右 → 山稜視差位移；滑鼠上下 → 天空極光亮度。輸出 interaction_check.json。"""
import json, os, time
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = "file:///" + os.path.join(HERE, "aurora.html").replace(os.sep, "/") + "?scale=0.5"
shots = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=False, args=["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"])
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto(url); time.sleep(1)
    for name, (x, y) in {"left_low": (60, 680), "right_low": (1220, 680), "right_high": (1220, 40)}.items():
        pg.mouse.move(x, y); time.sleep(2.5)
        path = os.path.join(HERE, f"_int_{name}.png"); pg.screenshot(path=path)
        shots[name] = np.asarray(Image.open(path).convert("L"), dtype=float)
        os.remove(path)
    b.close()
def ridge_profile(im):  # 近景山稜：每欄由下往上第一個「亮雪線」位置
    return im[360:, :].argmax(axis=0)
a, c = shots["left_low"], shots["right_low"]
best = min(range(-500, 501, 2), key=lambda s: np.abs(np.roll(a[560:700], s, axis=1)[:, 220:1060] - c[560:700, 220:1060]).mean())
sky_low = shots["right_low"][60:300, 200:1100].mean(); sky_high = shots["right_high"][60:300, 200:1100].mean()
out = {"near_ridge_horizontal_shift_px_left_vs_right_mouse": best,
       "sky_mean_luma_mouse_low": round(float(sky_low), 2), "sky_mean_luma_mouse_high": round(float(sky_high), 2),
       "pass": bool(abs(best) > 20 and sky_high > sky_low * 1.3)}
json.dump(out, open(os.path.join(HERE, "interaction_check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(out)
