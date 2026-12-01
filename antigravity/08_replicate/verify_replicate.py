import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DESIGN_PATH = ROOT / "materials" / "08_design" / "design_1440.png"
DIR = Path(__file__).resolve().parent
HTML_PATH = DIR / "index.html"


def compute_ssim(img1, img2):
    # Global + windowed luminance/structure SSIM on grayscale
    a = img1.astype(np.float64)
    b = img2.astype(np.float64)
    # Grayscale
    ga = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    gb = 0.299 * b[:, :, 0] + 0.587 * b[:, :, 1] + 0.114 * b[:, :, 2]
    # Downsample 2x2 blocks to get 8x8 local window stats cleanly with scipy.ndimage.uniform_filter
    from scipy.ndimage import uniform_filter
    C1 = (0.01 * 255) ** 2
    C2 = (0.03 * 255) ** 2
    mu1 = uniform_filter(ga, size=11)
    mu2 = uniform_filter(gb, size=11)
    mu1_sq, mu2_sq, mu1_mu2 = mu1 * mu1, mu2 * mu2, mu1 * mu2
    sigma1_sq = uniform_filter(ga * ga, size=11) - mu1_sq
    sigma2_sq = uniform_filter(gb * gb, size=11) - mu2_sq
    sigma12 = uniform_filter(ga * gb, size=11) - mu1_mu2
    ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / ((mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2))
    return float(ssim_map.mean())


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"],
        )

        # 1440px Desktop full-page screenshot
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(400)
        page.screenshot(path=str(DIR / "shot_1440.png"), full_page=True)

        # 390px Mobile full-page screenshot
        page_m = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page_m.goto(HTML_PATH.as_uri(), wait_until="networkidle")
        page_m.evaluate("() => document.fonts.ready")
        page_m.wait_for_timeout(400)
        page_m.screenshot(path=str(DIR / "shot_390.png"), full_page=True)
        mobile_overflow = page_m.evaluate("document.documentElement.scrollWidth > window.innerWidth")

        browser.close()

    ref = Image.open(DESIGN_PATH).convert("RGB")
    shot = Image.open(DIR / "shot_1440.png").convert("RGB")

    rw, rh = ref.size
    sw, sh = shot.size

    # Pad or crop shot to match ref height for pixel comparison (keep raw dimensions in JSON)
    H = max(rh, sh)
    ref_pad = Image.new("RGB", (rw, H), (246, 241, 231))
    ref_pad.paste(ref, (0, 0))
    shot_pad = Image.new("RGB", (rw, H), (246, 241, 231))
    shot_pad.paste(shot.crop((0, 0, min(rw, sw), sh)), (0, 0))

    arr_r = np.array(ref_pad, dtype=np.float32)
    arr_s = np.array(shot_pad, dtype=np.float32)
    abs_diff = np.abs(arr_r - arr_s)
    mae = float(abs_diff.mean())
    rmse = float(np.sqrt(np.mean((arr_r - arr_s) ** 2)))
    psnr = float(20 * math.log10(255.0 / rmse)) if rmse > 0 else 99.9
    max_ch_diff = abs_diff.max(axis=2)
    within_10 = float((max_ch_diff <= 10).mean() * 100.0)
    within_25 = float((max_ch_diff <= 25).mean() * 100.0)

    # Compare overlapping region (min height) for SSIM
    mh = min(rh, sh)
    ssim_val = compute_ssim(np.array(ref)[:mh, :rw], np.array(shot)[:mh, :rw])

    # Build visual diff_1440.png: side-by-side [Reference | Replicated | Amplified Error (4x)]
    err_vis = np.clip(abs_diff * 4.0, 0, 255).astype(np.uint8)
    err_img = Image.fromarray(err_vis)
    diff_canvas = Image.new("RGB", (rw * 3, H), (240, 240, 240))
    diff_canvas.paste(ref_pad, (0, 0))
    diff_canvas.paste(shot_pad, (rw, 0))
    diff_canvas.paste(err_img, (rw * 2, 0))
    # Resize 50% width so file is crisp & quick to inspect
    diff_canvas = diff_canvas.resize((rw * 3 // 2, H // 2), Image.Resampling.LANCZOS)
    diff_canvas.save(DIR / "diff_1440.png")

    sim = {
        "design_size_px": [rw, rh],
        "replicated_1440_size_px": [sw, sh],
        "height_diff_px": int(sh - rh),
        "mobile_390_horizontal_overflow": bool(mobile_overflow),
        "ssim": round(ssim_val, 4),
        "mae_rgb_0_to_255": round(mae, 2),
        "rmse_rgb_0_to_255": round(rmse, 2),
        "psnr_db": round(psnr, 2),
        "pixels_within_10_pct": round(within_10, 2),
        "pixels_within_25_pct": round(within_25, 2),
        "method": "Playwright Chrome 1440px full-page screenshot (after document.fonts.ready) compared against design_1440.png via 11x11 windowed luminance SSIM, RGB MAE/RMSE/PSNR, and per-pixel tolerance ratios; diff_1440.png shows Reference | Replicated | 4x Amplified Absolute Error.",
    }
    (DIR / "similarity.json").write_text(json.dumps(sim, indent=2, ensure_ascii=False), encoding="utf-8")
    print("SIMILARITY:", json.dumps(sim, ensure_ascii=False))


if __name__ == "__main__":
    main()
