# -*- coding: utf-8 -*-
"""以「有畫面」的 Chrome（實體 GPU）開啟 ?demo=1，視窗內容 1920×1080，暖機後連續量測 10 秒 FPS，輸出 perf.json。
用法：python measure_perf.py [額外查詢字串，例如 "&quality=high"] [輸出檔名]"""
import json, os, sys, time, threading, functools, http.server
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
extra = sys.argv[1] if len(sys.argv) > 1 else ''
outname = sys.argv[2] if len(sys.argv) > 2 else 'perf.json'
warmup = 8.0
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False, args=['--ignore-gpu-blocklist', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding',
                                                                   '--disable-background-timer-throttling', '--window-position=0,0', '--window-size=1936,1200'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html?demo=1&time=17{extra}')
    pg.wait_for_function('window.__game !== undefined', timeout=120000)
    time.sleep(warmup)
    t0 = pg.evaluate('performance.now()')
    time.sleep(10.4)
    data = pg.evaluate(f'window.__perf.frames.filter(f => f.t >= {t0})')
    info = pg.evaluate("""(() => { const gl = document.createElement('canvas').getContext('webgl2'); const e = gl.getExtension('WEBGL_debug_renderer_info');
        const c = document.getElementById('c'); return { gpu: e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), canvas: [c.width, c.height], css: [innerWidth, innerHeight],
        dpr: devicePixelRatio, q: window.__game.G.qLevel, sim: window.__game.P.time }; })()""")
    b.close()
fr = [f for f in data if f['t'] - data[0]['t'] <= 10000]
t0f = fr[0]['t']; dur = (fr[-1]['t'] - t0f) / 1000
per = [sum(1 for f in fr if k * 1000 <= f['t'] - t0f < (k + 1) * 1000) for k in range(10)]
dts = sorted(f['dt'] for f in fr[1:])
levels = {}
for f in fr: levels[f['q']] = levels.get(f['q'], 0) + 1
out = {
    'test': 'Chrome 158（有畫面模式、實體 GPU），視窗內容 1920×1080，開啟 index.html?demo=1&time=17（自動示範行駛中），暖機 %d 秒後連續量測 10 秒' % warmup,
    'gpu': info['gpu'], 'viewport_css': info['css'], 'device_pixel_ratio': info['dpr'], 'canvas_px_at_end': info['canvas'],
    'measure_seconds': round(dur, 3), 'frames': len(fr), 'avg_fps': round((len(fr) - 1) / dur, 2),
    'min_fps_per_1s_window': min(per), 'fps_per_1s_window': per,
    'worst_frame_ms': round(dts[-1], 2), 'p95_frame_ms': round(dts[int(len(dts) * 0.95)], 2),
    'quality_levels_used': {({'high': '高', 'medium': '中', 'low': '低'})[k]: v for k, v in levels.items()},
    'quality_at_end': info['q'], 'query': extra or '(預設：畫質自動)', 'page_errors': errs,
    'note': 'FPS 以 requestAnimationFrame 間隔計算，受 60Hz 螢幕更新率上限限制。畫質自動模式：連續 2 秒低於 45 FPS 就降一級（高→中→低）。',
}
json.dump(out, open(os.path.join(HERE, outname), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps({k: out[k] for k in ('gpu', 'avg_fps', 'min_fps_per_1s_window', 'fps_per_1s_window', 'worst_frame_ms', 'quality_levels_used', 'canvas_px_at_end', 'page_errors')}, ensure_ascii=False))
