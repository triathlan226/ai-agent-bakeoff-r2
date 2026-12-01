# -*- coding: utf-8 -*-
"""以「有畫面」的 Chrome（使用實體 GPU）開啟 aurora.html，視窗內容 1920×1080，
暖機 4 秒後連續量測 10 秒，輸出 fps.json 與 preview.png。"""
import json, os, sys, time, statistics
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = "file:///" + os.path.join(HERE, "aurora.html").replace(os.sep, "/")
extra = sys.argv[1] if len(sys.argv) > 1 else ""
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=False, args=[
        "--ignore-gpu-blocklist", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
        "--disable-background-timer-throttling", "--window-position=0,0", "--window-size=1936,1200"])
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(url + extra)
    pg.mouse.move(1100, 330)
    time.sleep(4.0)
    t_start = pg.evaluate("performance.now()")
    time.sleep(10.3)
    data = pg.evaluate(f"""(() => {{ const t0 = {t_start} - (performance.timeOrigin ? 0 : 0);
        const s = window.__aurora; const base = performance.now() - s.frames[s.frames.length-1].t;
        return {{ frames: s.frames.filter(f => f.t + base >= {t_start}), scaleLog: s.scaleLog }}; }})()""")
    info = pg.evaluate("""(() => { const gl = document.createElement('canvas').getContext('webgl2');
        const ext = gl.getExtension('WEBGL_debug_renderer_info');
        return { renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), vendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : '',
                 inner: [innerWidth, innerHeight], dpr: devicePixelRatio }; })()""")
    pg.screenshot(path=os.path.join(HERE, "preview.png" if not extra else "_autoscale_shot.png"))
    b.close()
fr = data["frames"]
t0 = fr[0]["t"]; fr = [f for f in fr if f["t"] - t0 <= 10000.0]
dur = (fr[-1]["t"] - fr[0]["t"]) / 1000
avg = (len(fr) - 1) / dur
per_sec = []
for k in range(10):
    n = sum(1 for f in fr if k * 1000 <= f["t"] - t0 < (k + 1) * 1000)
    per_sec.append(n)
dts = [f["dt"] for f in fr[1:]]
res_used = sorted({(f["w"], f["h"]) for f in fr})
out = {
    "test": "Chrome 158（有畫面模式、實體 GPU），視窗內容 1920×1080（devicePixelRatio=%s），暖機 4 秒後連續量測 10 秒" % info["dpr"],
    "gpu": info["renderer"], "gpu_vendor": info["vendor"], "viewport_css_px": info["inner"],
    "measure_seconds": round(dur, 3), "frames": len(fr),
    "avg_fps": round(avg, 2),
    "min_fps_per_1s_window": min(per_sec), "fps_per_1s_window": per_sec,
    "min_instant_fps_worst_frame": round(1000 / max(dts), 2), "max_frame_ms": round(max(dts), 2),
    "p95_frame_ms": round(sorted(dts)[int(len(dts) * 0.95)], 2),
    "render_resolution_used": [f"{w}×{h}" for w, h in res_used],
    "render_scale_used": [round(w / 1920, 3) for w, h in res_used],
    "auto_scale_log_since_load": data["scaleLog"],
    "page_errors": errs,
    "note": "rAF 受螢幕更新率（60Hz）上限限制，故平均值最高約 60。算繪解析度低於 1920×1080 時，畫布以 CSS 拉伸至全螢幕。",
}
json.dump(out, open(os.path.join(HERE, "fps.json" if not extra else "fps_autoscale_test.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: out[k] for k in ("gpu", "avg_fps", "min_fps_per_1s_window", "min_instant_fps_worst_frame", "render_resolution_used", "page_errors")}, ensure_ascii=False))
print(data["scaleLog"])
