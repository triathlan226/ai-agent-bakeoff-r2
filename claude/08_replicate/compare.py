# -*- coding: utf-8 -*-
"""截圖 index.html（1440 與 390 寬）並與設計稿比對，輸出 shot_1440.png、diff_1440.png、shot_390.png、similarity.json。"""
import json, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, "..", "materials", "08_design", "design_1440.png")
url = "file:///" + os.path.join(HERE, "index.html").replace(os.sep, "/")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(url); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    fonts = pg.evaluate("[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight).slice(0,10)")
    pg.screenshot(path=os.path.join(HERE, "shot_1440.png"), full_page=True)
    m = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    m.goto(url); m.wait_for_load_state("networkidle"); m.evaluate("document.fonts.ready"); m.wait_for_timeout(500)
    m.screenshot(path=os.path.join(HERE, "shot_390.png"), full_page=True)
    overflow = m.evaluate("document.documentElement.scrollWidth")
    b.close()
d = Image.open(DESIGN).convert("RGB"); s = Image.open(os.path.join(HERE, "shot_1440.png")).convert("RGB")
H = min(d.height, s.height)
dc, sc = d.crop((0, 0, 1440, H)), s.crop((0, 0, 1440, H))
A, B = np.asarray(dc, float), np.asarray(sc, float)
mad = np.abs(A - B).mean()
pix_ok = (np.abs(A - B).max(axis=2) <= 16).mean()
# SSIM（灰階、8×8 區塊）
def ssim(x, y, k=8):
    x = x[:x.shape[0] // k * k, :x.shape[1] // k * k]; y = y[:x.shape[0], :x.shape[1]]
    xs = x.reshape(x.shape[0] // k, k, x.shape[1] // k, k); ys = y.reshape(xs.shape)
    mx, my = xs.mean((1, 3)), ys.mean((1, 3)); vx, vy = xs.var((1, 3)), ys.var((1, 3))
    cov = ((xs - mx[:, None, :, None]) * (ys - my[:, None, :, None])).mean((1, 3))
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    return float((((2 * mx * my + c1) * (2 * cov + c2)) / ((mx ** 2 + my ** 2 + c1) * (vx + vy + c2))).mean())
g = lambda a: a @ [0.299, 0.587, 0.114]
ss = ssim(g(A), g(B))
# 差異疊圖：左＝設計稿、中＝實作、右＝差異熱度（紅色越亮差越多）
diff = np.abs(A - B).max(axis=2)
heat = np.zeros_like(A); heat[..., 0] = np.clip(diff * 3, 0, 255); base = g(A)[..., None] * 0.35
ov = np.clip(base + heat, 0, 255).astype(np.uint8)
canvas = Image.new("RGB", (1440 * 3 + 40, H + 60), "white")
canvas.paste(dc, (0, 60)); canvas.paste(sc, (1460, 60)); canvas.paste(Image.fromarray(ov), (2920, 60))
dr = ImageDraw.Draw(canvas); f = ImageFont.truetype("C:/Windows/Fonts/msjhbd.ttc", 32)
for x, t in ((10, "設計稿 design_1440.png"), (1470, "實作截圖 shot_1440.png"), (2930, "差異（紅＝像素差）")): dr.text((x, 12), t, fill="black", font=f)
canvas.save(os.path.join(HERE, "diff_1440.png"))
# 逐區段誤差，供修正
rows = [(y, float(np.abs(A[y:y + 50] - B[y:y + 50]).mean())) for y in range(0, H, 50)]
res = {"design_size": list(d.size), "shot_size": list(s.size), "compared_height": H,
       "mean_abs_diff_0_255": round(float(mad), 3), "similarity_from_mad": round(1 - float(mad) / 255, 4),
       "pixels_within_16_levels": round(float(pix_ok), 4), "ssim_gray_8x8": round(ss, 4),
       "height_difference_px": s.height - d.height, "mobile_390_scrollWidth": overflow, "fonts_loaded": fonts}
if "--final" in sys.argv:
    res["method"] = ("Chrome 158（Playwright）以 1440×900 視窗、devicePixelRatio=1 截整頁，與設計稿逐像素比對（比對高度取兩者較小值）。"
                     "指標：(1) 平均絕對色差 MAD（0–255），similarity_from_mad = 1−MAD/255；(2) 每像素 RGB 最大差 ≤16 的比例；"
                     "(3) 灰階 SSIM（8×8 不重疊區塊平均）。diff_1440.png 為三聯圖：設計稿／實作／差異熱度。")
    res["worst_bands"] = sorted(rows, key=lambda r: -r[1])[:8]
    json.dump(res, open(os.path.join(HERE, "similarity.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("shot_size", "mean_abs_diff_0_255", "pixels_within_16_levels", "ssim_gray_8x8", "height_difference_px", "mobile_390_scrollWidth")}, ensure_ascii=False))
print("fonts", fonts)
print("worst", sorted(rows, key=lambda r: -r[1])[:10])
