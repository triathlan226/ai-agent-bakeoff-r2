# -*- coding: utf-8 -*-
"""以 Chrome 開啟 index.html（本機 HTTP 伺服器），回報錯誤、載入時間與狀態；可選 ?demo=1&turbo=N 跑完示範。"""
import json, os, sys, time, threading, functools, http.server
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
qs = sys.argv[1] if len(sys.argv) > 1 else ''
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 6
shot = sys.argv[3] if len(sys.argv) > 3 else None
headed = '--headed' in sys.argv
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=not headed, args=['--ignore-gpu-blocklist', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []; pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e))); pg.on('console', lambda m: errs.append(m.type + ' ' + m.text) if m.type in ('error', 'warning') else None)
    t0 = time.time(); pg.goto(f'http://127.0.0.1:{port}/index.html{qs}')
    try: pg.wait_for_function('window.__game !== undefined', timeout=120000)
    except Exception as e: errs.append('TIMEOUT ' + str(e))
    print('load s', round(time.time() - t0, 1))
    end = time.time() + wait
    while time.time() < end:
        r = pg.evaluate('window.__result || null')
        if r: break
        if '--log' in sys.argv: print(pg.evaluate('(() => { const g = window.__game, P = g.P; return [Math.round(P.time), Math.round(P.s), +P.lat.toFixed(1), +P.v.toFixed(1), P.cp, Math.round(P.fuel), P.collisions, P.redLights, g.BOT.mode, g.G.qLevel]; })()'))
        time.sleep(3)
    st = pg.evaluate('(() => { const g = window.__game; if (!g) return null; const P = g.P; return { state: g.G.state, s: P.s, lat: P.lat, v: P.v, cp: P.cp, fuel: P.fuel, col: P.collisions, red: P.redLights, t: P.time, bot: g.BOT.mode, loop: g.LOOP, q: g.G.qLevel }; })()')
    print(json.dumps(st, ensure_ascii=False)); print('result', pg.evaluate('window.__result || null'))
    if shot: pg.screenshot(path=shot)
    if '--col' in sys.argv: print(json.dumps(pg.evaluate('(window.__colLog||[]).slice(0,40)'), ensure_ascii=False))
    b.close()
for e in errs[:20]: print(e)
