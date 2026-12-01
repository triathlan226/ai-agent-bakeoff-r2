import json
import math
import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

DIR = Path(__file__).resolve().parent
SVG_PATH = DIR / "magpie_bike.svg"
CHECK_PATH = DIR / "check.json"
CONTACT_PATH = DIR / "frames_contact.png"
MP4_PATH = DIR / "preview.mp4"
TMP_FRAMES = DIR / "_tmp_frames"


def measure_script():
    return """(t) => {
        const svg = document.querySelector('svg');
        svg.pauseAnimations();
        svg.setCurrentTime(t);
        // Force style/layout flush
        svg.getBoundingClientRect();

        function centerOf(el) {
            const r = el.getBoundingClientRect();
            return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
        }
        const fl = centerOf(document.querySelector('#foot-left circle'));
        const pl = centerOf(document.querySelector('#pedal-left-center'));
        const fr = centerOf(document.querySelector('#foot-right circle'));
        const pr = centerOf(document.querySelector('#pedal-right-center'));

        const dl = Math.hypot(fl.x - pl.x, fl.y - pl.y);
        const dr = Math.hypot(fr.x - pr.x, fr.y - pr.y);

        const foreX = document.querySelector('#bg-fore').getCTM().e;
        const midX = document.querySelector('#bg-mid').getCTM().e;
        const farX = document.querySelector('#bg-far').getCTM().e;

        return {
            t,
            left_foot: fl,
            left_pedal: pl,
            left_dist_px: Number(dl.toFixed(4)),
            right_foot: fr,
            right_pedal: pr,
            right_dist_px: Number(dr.toFixed(4)),
            bg_fore_x: Number(foreX.toFixed(3)),
            bg_mid_x: Number(midX.toFixed(3)),
            bg_far_x: Number(farX.toFixed(3)),
        };
    }"""


def main():
    if TMP_FRAMES.exists():
        shutil.rmtree(TMP_FRAMES)
    TMP_FRAMES.mkdir(parents=True)

    # Verify no JS / external image / base64 in SVG
    svg_text = SVG_PATH.read_text(encoding="utf-8")
    assert "<script" not in svg_text.lower(), "SVG must not contain <script>"
    assert "data:image" not in svg_text.lower(), "SVG must not contain base64 image"
    assert "<image" not in svg_text.lower(), "SVG must not contain <image>"

    samples = []
    contact_imgs = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 1200, "height": 800})
        page.goto(SVG_PATH.as_uri())
        page.wait_for_selector("svg")

        fn = measure_script()
        # 12 frames at t = k/3 (k = 0..11)
        for k in range(12):
            t = k / 3.0
            res = page.evaluate(fn, t)
            samples.append(res)
            p_png = TMP_FRAMES / f"contact_{k:02d}.png"
            page.screenshot(path=str(p_png))
            contact_imgs.append((t, p_png))

        # Check loop continuity at t = 4.0 vs t = 0.0
        res_t4 = page.evaluate(fn, 4.0)

        # Render 120 frames (4s @ 30fps) for preview.mp4
        for i in range(120):
            t = i / 30.0
            page.evaluate(
                """(t) => {
                    const svg = document.querySelector('svg');
                    svg.pauseAnimations();
                    svg.setCurrentTime(t);
                }""",
                t,
            )
            page.screenshot(path=str(TMP_FRAMES / f"frame_{i:04d}.png"))

        browser.close()

    # Build 4x3 contact sheet (each tile 600x400 -> 2400x1200)
    tile_w, tile_h = 600, 400
    sheet = Image.new("RGB", (tile_w * 4, tile_h * 3), (24, 30, 41))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 22)
    except Exception:
        font = ImageFont.load_default()

    for idx, (t, img_path) in enumerate(contact_imgs):
        im = Image.open(img_path).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        col = idx % 4
        row = idx // 4
        x0, y0 = col * tile_w, row * tile_h
        sheet.paste(im, (x0, y0))
        s = samples[idx]
        label = f"#{idx+1:02d} t={t:.2f}s | L:{s['left_dist_px']:.2f}px R:{s['right_dist_px']:.2f}px"
        draw.rectangle([x0 + 8, y0 + 8, x0 + 390, y0 + 40], fill=(15, 23, 42))
        draw.text((x0 + 16, y0 + 12), label, fill=(248, 250, 252), font=font)

    sheet.save(CONTACT_PATH)

    # Encode 3 loops via ffmpeg
    cmd = [
        "ffmpeg",
        "-y",
        "-stream_loop",
        "2",
        "-framerate",
        "30",
        "-i",
        str(TMP_FRAMES / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(MP4_PATH),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    shutil.rmtree(TMP_FRAMES)

    max_left = max(s["left_dist_px"] for s in samples)
    max_right = max(s["right_dist_px"] for s in samples)
    report = {
        "duration_seconds": 4.0,
        "wheel_radius_px": round(1200.0 / (4.0 * math.pi), 6),
        "wheel_circumference_px": 600.0,
        "wheel_rotations_per_cycle": 2.0,
        "expected_ground_travel_px": 1200.0,
        "max_left_foot_pedal_dist_px": max_left,
        "max_right_foot_pedal_dist_px": max_right,
        "all_within_4px": max_left <= 4.0 and max_right <= 4.0,
        "loop_continuity_t4_vs_t0": {
            "t0_right_foot": samples[0]["right_foot"],
            "t4_right_foot": res_t4["right_foot"],
            "delta_px": round(
                math.hypot(
                    samples[0]["right_foot"]["x"] - res_t4["right_foot"]["x"],
                    samples[0]["right_foot"]["y"] - res_t4["right_foot"]["y"],
                ),
                4,
            ),
        },
        "samples": samples,
    }
    CHECK_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done! max_left={max_left}px, max_right={max_right}px, loop_delta={report['loop_continuity_t4_vs_t0']['delta_px']}px")


if __name__ == "__main__":
    main()
