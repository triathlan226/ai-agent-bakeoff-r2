# -*- coding: utf-8 -*-
"""用 Chromium 實際算繪 magpie_bike.svg：
1. 以 SVG DOM 的 pauseAnimations()/setCurrentTime() 定格，量測腳掌與踏板中心距離（螢幕座標）。
2. 量測近景位移 vs 車輪轉角×半徑、首尾影格像素差。
3. 產生 frames_contact.png（12 格）與 preview.mp4（3 循環，30fps）。
"""
import json, math, os, subprocess, sys, shutil
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "magpie_bike.svg")
TMP = os.path.join(HERE, "_frames")
FPS = 30
CYCLE = 4.0
R = 56.0

MEASURE_JS = r"""
(t) => {
  const svg = document.getElementById('root');
  svg.pauseAnimations();
  svg.setCurrentTime(t);
  const pt = (id, x=0, y=0) => {
    const el = document.getElementById(id);
    const m = el.getScreenCTM();
    const p = svg.createSVGPoint(); p.x = x; p.y = y;
    const q = p.matrixTransform(m);
    return [q.x, q.y];
  };
  const endOf = (id) => {
    const el = document.getElementById(id);
    const len = el.getTotalLength();
    const a = el.getPointAtLength(len), b = el.getPointAtLength(0);
    const m = el.getScreenCTM();
    const pa = svg.createSVGPoint(); pa.x=a.x; pa.y=a.y;
    const pb = svg.createSVGPoint(); pb.x=b.x; pb.y=b.y;
    return [pb.matrixTransform(m), pa.matrixTransform(m)].map(q=>[q.x,q.y]);
  };
  const near = document.getElementById('nearLayer').transform.animVal; 
  const far = document.getElementById('farLayer').transform.animVal; 
  const sp = document.getElementById('wheel_rear_spokes').transform.animVal;
  let ang = null;
  if (sp.numberOfItems) ang = sp.getItem(0).angle;
  return {
    footL: pt('foot_L'), footR: pt('foot_R'), pedalL: pt('pedal_L'), pedalR: pt('pedal_R'),
    thighL: endOf('thigh_L'), shinL: endOf('shin_L'), thighR: endOf('thigh_R'), shinR: endOf('shin_R'),
    nearX: near.numberOfItems ? near.getItem(0).matrix.e : 0, farX: far.numberOfItems ? far.getItem(0).matrix.e : 0, wheelAngle: ang
  };
}
"""


def d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def main():
    if os.path.isdir(TMP):
        shutil.rmtree(TMP)
    os.makedirs(TMP)
    url = "file:///" + SVG.replace("\\", "/")
    results = []
    dense = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1200, "height": 800})
        pg.goto(url)
        pg.wait_for_timeout(800)
        # 12 個時間點
        for i in range(12):
            t = i / 3
            m = pg.evaluate(MEASURE_JS, t)
            dl, dr = d(m["footL"], m["pedalL"]), d(m["footR"], m["pedalR"])
            results.append({"frame": i, "t_sec": round(t, 4),
                            "left_foot_px": [round(v, 3) for v in m["footL"]],
                            "left_pedal_px": [round(v, 3) for v in m["pedalL"]],
                            "left_distance_px": round(dl, 4),
                            "right_foot_px": [round(v, 3) for v in m["footR"]],
                            "right_pedal_px": [round(v, 3) for v in m["pedalR"]],
                            "right_distance_px": round(dr, 4),
                            "left_knee_px": [round(v, 2) for v in m["thighL"][1]],
                            "right_knee_px": [round(v, 2) for v in m["thighR"][1]],
                            "near_layer_x": round(m["nearX"], 3),
                            "far_layer_x": round(m["farX"], 3)})
            pg.screenshot(path=os.path.join(TMP, f"c{i:02d}.png"))
        # 密集取樣（每 1/60 秒，共 4 秒）：最大距離、腿部連接、背景 vs 車輪
        max_foot = 0
        max_joint_gap = 0
        max_slip = 0
        knee_angles = []
        for k in range(389):
            t = k / 97
            m = pg.evaluate(MEASURE_JS, t)
            max_foot = max(max_foot, d(m["footL"], m["pedalL"]), d(m["footR"], m["pedalR"]))
            for side in "LR":
                th, sh = m["thigh" + side], m["shin" + side]
                max_joint_gap = max(max_joint_gap, d(th[1], sh[0]))
                v1 = (th[0][0] - th[1][0], th[0][1] - th[1][1])
                v2 = (sh[1][0] - sh[0][0], sh[1][1] - sh[0][1])
                ang = math.degrees(math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))))
                knee_angles.append(ang)
            # 不打滑：近景位移 = 車輪累積轉角 × R
            # 車輪轉角（度）由 SMIL 讀出；累積弧長 = 轉角 × R，近景位移應為其負值（模一個循環）
            wheel_turns = (t % CYCLE) / CYCLE * 4  # 每循環 4 圈
            expected = -wheel_turns * 2 * math.pi * R
            if m["wheelAngle"] is not None:
                ang_expected = (wheel_turns * 360) % 360
                assert abs(((m["wheelAngle"] - ang_expected + 180) % 360) - 180) < 0.5, (t, m["wheelAngle"], ang_expected)
            slip = abs(m["nearX"] - expected)
            max_slip = max(max_slip, slip)
        # 首尾一致：t=0 與 t=4 的像素差
        pg.evaluate(MEASURE_JS, 0)
        pg.screenshot(path=os.path.join(TMP, "t0.png"))
        pg.evaluate(MEASURE_JS, 4.0)
        pg.screenshot(path=os.path.join(TMP, "t4.png"))
        pg.evaluate(MEASURE_JS, 3.999)
        pg.screenshot(path=os.path.join(TMP, "t3999.png"))
        # 影片影格
        for k in range(int(3 * CYCLE * FPS)):
            t = (k / FPS)
            pg.evaluate(MEASURE_JS, t)
            pg.screenshot(path=os.path.join(TMP, f"v{k:04d}.png"))
        b.close()

    a0 = Image.open(os.path.join(TMP, "t0.png")).convert("RGB")
    a4 = Image.open(os.path.join(TMP, "t4.png")).convert("RGB")
    a3 = Image.open(os.path.join(TMP, "t3999.png")).convert("RGB")
    diff = ImageChops.difference(a0, a4)
    loop_max_diff = max(c[1] for c in diff.getextrema())
    import numpy as np
    d03 = np.abs(np.asarray(a0, dtype=int) - np.asarray(a3, dtype=int))
    loop_near_end_mean = float(d03.mean())

    # 拼圖
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 22)
    tw, th = 400, 267
    sheet = Image.new("RGB", (tw * 4, (th + 34) * 3), "white")
    dr = ImageDraw.Draw(sheet)
    for i in range(12):
        im = Image.open(os.path.join(TMP, f"c{i:02d}.png")).convert("RGB").resize((tw, th), Image.LANCZOS)
        x, y = (i % 4) * tw, (i // 4) * (th + 34)
        sheet.paste(im, (x, y + 34))
        dr.text((x + 8, y + 4), f"第 {i + 1} 格  t = {i}/3 秒（{i / 3:.3f}s）", fill="black", font=font)
    sheet.save(os.path.join(HERE, "frames_contact.png"))

    # 影片
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(TMP, "v%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(HERE, "preview.mp4")], check=True)

    out = {
        "method": "Playwright Chromium 載入 SVG，以 SVGSVGElement.pauseAnimations()+setCurrentTime(t) 定格，"
                  "用 getScreenCTM() 取得腳掌群組原點（腳掌接觸中心）與踏板群組原點（踏板中心）的螢幕座標，計算歐氏距離。",
        "threshold_px": 4,
        "frames": results,
        "max_distance_12_frames_px": round(max(max(r["left_distance_px"], r["right_distance_px"]) for r in results), 4),
        "dense_check_389_samples_every_1_97s": {
            "max_foot_pedal_distance_px": round(max_foot, 4),
            "max_thigh_shin_joint_gap_px": round(max_joint_gap, 4),
            "knee_angle_range_deg": [round(min(knee_angles), 2), round(max(knee_angles), 2)],
            "max_background_vs_wheel_slip_px": round(max_slip, 4),
        },
        "physics": {
            "wheel_radius_px": R, "wheel_revs_per_cycle": 4, "crank_revs_per_cycle": 2,
            "near_layer_shift_per_cycle_px": round(4 * 2 * math.pi * R, 4),
            "far_layer_shift_per_cycle_px": round(2 * 2 * math.pi * R, 4),
            "parallax_ratio_far_to_near": 0.5,
        },
        "loop_check": {"t0_vs_t4_max_pixel_diff": loop_max_diff,
                       "t0_vs_t3.999_mean_abs_diff": round(loop_near_end_mean, 4)},
        "pass": bool(max_foot <= 4 and loop_max_diff == 0),
    }
    with open(os.path.join(HERE, "check.json"), "w", encoding="utf-8") as fp:
        json.dump(out, fp, ensure_ascii=False, indent=2)
    print(json.dumps({k: out[k] for k in ("max_distance_12_frames_px", "dense_check_389_samples_every_1_97s", "loop_check", "pass")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
