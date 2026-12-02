# -*- coding: utf-8 -*-
"""截圖工具：開 ?demo=1，加速到指定模擬秒數再以 1 倍速截圖。用法：python shots.py "<query>" t1:name1 t2:name2 ...  [--headed] [--out DIR]"""
import json, os, sys, time, threading, functools, http.server
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
qs = sys.argv[1]; out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else HERE
import re
targets = [a for a in sys.argv[2:] if re.match(r"^(\d+(\.\d+)?|red|result|view\d+|pre\d+|s\d+(\.\d+)?):[^/:]+$", a)]
size = (1920, 1080) if '--big' in sys.argv else (1280, 720)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless='--headed' not in sys.argv, args=['--ignore-gpu-blocklist', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling'])
    pg = b.new_page(viewport={'width': size[0], 'height': size[1]}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html{qs}'); pg.wait_for_function('window.__game !== undefined', timeout=120000); time.sleep(1)
    for tg in targets:
        cond, name = tg.split(':', 1)
        pg.evaluate('window.__setTurbo(20)')
        if cond.startswith('red'):  # 等待在紅燈前停下
            pg.wait_for_function('(() => { const g = window.__game, P = g.P; return g.INTERS.some(I => { const d = ((I.s - 9 - P.s) % g.LOOP + g.LOOP) % g.LOOP; return d < 25 && Math.abs(P.v) < 0.3 && g.lightState(I, g.G.t).ring === "R"; }); })()', timeout=600000, polling=100)
        elif cond.startswith('pre'):
            k = int(cond[3:]); dist = lambda lim: f'(() => {{ const g = window.__game, P = g.P; const d = ((g.CPS[{k}].s - P.s) % g.LOOP + g.LOOP) % g.LOOP; return P.cp === {k} && d < {lim} && P.time > 2; }})()'
            pg.wait_for_function(dist(450), timeout=900000, polling=50); pg.evaluate('window.__setTurbo(1)'); pg.wait_for_function(dist(95), timeout=900000, polling=50)
        elif cond.startswith('s'):
            v = float(cond[1:]); w = lambda a, bb: f'(() => {{ const P = window.__game.P; return P.time > 5 && P.s >= {v} - {a} && P.s < {v} + {bb}; }})()'
            pg.wait_for_function(w(400, 0), timeout=900000, polling=50); pg.evaluate('window.__setTurbo(1)'); pg.wait_for_function(w(0, 40), timeout=900000, polling=50)
        elif cond.startswith('view'):
            pg.evaluate(f'window.__debugView({int(cond[4:])})'); time.sleep(0.5)
        elif cond == 'result':
            pg.wait_for_function('window.__result !== undefined', timeout=900000, polling=200)
        else:
            pg.wait_for_function(f'window.__game.P.time >= {float(cond)}', timeout=600000, polling=100)
        pg.evaluate('window.__setTurbo(1)'); time.sleep(1.5)
        pg.screenshot(path=os.path.join(out, name))
        print(name, pg.evaluate('(() => { const P = window.__game.P; return [Math.round(P.time), Math.round(P.s), P.cp, +P.v.toFixed(1)]; })()'))
    b.close()
print('errors', errs[:5])
