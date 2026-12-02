# -*- coding: utf-8 -*-
"""以實際速度（turbo=1）在有畫面的 Chrome 跑完一次 index.html?demo=1，寫入 demo_result.json，並擷取結算畫面 shot_result.png（1920×1080）。"""
import json, os, time, threading, functools, http.server, datetime
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False, args=['--ignore-gpu-blocklist', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--window-position=0,0', '--window-size=1936,1200'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    started = datetime.datetime.now()
    pg.goto(f'http://127.0.0.1:{port}/index.html?demo=1'); pg.wait_for_function('window.__game !== undefined', timeout=120000)
    t0 = time.time(); log = []
    while time.time() - t0 < 1500:
        r = pg.evaluate('window.__result || null')
        if r: break
        log.append(pg.evaluate('(() => { const P = window.__game.P; return [Math.round(P.time), Math.round(P.s), P.cp, Math.round(P.fuel), P.collisions, P.redLights, window.__game.G.qLevel, window.__game.G.weather]; })()'))
        time.sleep(10)
    time.sleep(2.5)
    pg.screenshot(path=os.path.join(HERE, 'shot_result.png'))
    extra = pg.evaluate('(() => { const P = window.__game.P; return { refuels: P.refuels, odometer_m: Math.round(P.odo), grade: document.getElementById("rGrade").textContent, onscreen: document.getElementById("rJson").textContent }; })()')
    b.close()
out = dict(r or {'finished': False})
out['run_info'] = {'url': 'index.html?demo=1（實際速度 turbo=1，未指定時刻／天氣，畫質自動）', 'browser': 'Chrome 158（Playwright 驅動、有畫面模式、Intel UHD）',
                   'started_at': started.strftime('%Y-%m-%d %H:%M:%S'), 'wall_clock_seconds': round(time.time() - t0, 1), **extra, 'page_errors': errs,
                   'progress_log_every_10s': ['模擬秒,s(公尺),打卡,油量,碰撞,闖紅燈,畫質,天氣'] + [','.join(map(str, x)) for x in log]}
json.dump(out, open(os.path.join(HERE, 'demo_result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps({k: out[k] for k in out if k != 'run_info'}, ensure_ascii=False), out['run_info']['wall_clock_seconds'], extra)
