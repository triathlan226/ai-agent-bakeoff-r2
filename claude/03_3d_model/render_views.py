# -*- coding: utf-8 -*-
"""1) 把 glb 以 base64 嵌入 viewer.html（file:// 備援）  2) 用本機 HTTP 伺服器 + Chrome 以 three.js GLTFLoader 載入，
擷取四個視角  3) 同時以 file:// 開啟驗證內嵌備援  4) 匯整 model_stats.json"""
import base64, json, os, subprocess, sys, threading, http.server, functools, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
glb = open(os.path.join(HERE, 'street_corner.glb'), 'rb').read()
tpl = open(os.path.join(HERE, 'viewer_template.html'), encoding='utf-8').read()
open(os.path.join(HERE, 'viewer.html'), 'w', encoding='utf-8').write(tpl.replace('__GLB_BASE64__', base64.b64encode(glb).decode()))

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE)
Handler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--enable-gpu"])
    errs = []
    for v in ('front', 'side', 'top', '45'):
        pg = b.new_page(viewport={"width": 1600, "height": 1000})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
        pg.goto(f"http://127.0.0.1:{port}/viewer.html?view={v}&ui=0")
        pg.wait_for_function("window.__ready === true", timeout=60000)
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(HERE, f"render_{v}.png"))
        res['http'] = pg.evaluate("window.__loadInfo")
        pg.close()
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    pg.goto(f"http://127.0.0.1:{port}/viewer.html")
    pg.wait_for_function("window.__ready === true", timeout=60000); pg.wait_for_timeout(800)
    pg.click("text=Scooter_FrontWheel"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(HERE, "viewer_ui.png"))
    pg.close()
    pg = b.new_page(viewport={"width": 1000, "height": 700})
    pg.goto('file:///' + os.path.join(HERE, 'viewer.html').replace(os.sep, '/'))
    pg.wait_for_function("window.__ready === true", timeout=60000)
    res['file'] = pg.evaluate("window.__loadInfo")
    b.close()
srv.shutdown()
res['errors'] = errs
json.dump(res, open(os.path.join(HERE, '_render_info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False))
