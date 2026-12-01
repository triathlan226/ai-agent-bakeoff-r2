# -*- coding: utf-8 -*-
"""以 Chrome 執行 game.html?autoplay=1，等待 window.__result，期間擷取三張截圖。
用法：python test_autoplay.py [turbo]   turbo=1 為實際速度。"""
import json, sys, time, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
turbo = int(sys.argv[1]) if len(sys.argv) > 1 else 1
shots = '--shots' in sys.argv
url = "file:///" + os.path.join(HERE, "game.html").replace("\\", "/") + f"?autoplay=1" + (f"&turbo={turbo}" if turbo > 1 else "")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg = b.new_page(viewport={"width": 960, "height": 544})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(url)
    t0 = time.time(); taken = set(); res = None
    while time.time() - t0 < 900:
        st = pg.evaluate("() => ({s: window.__game.state, lv: window.__game.levelIdx, x: window.__game.player ? window.__game.player.x : 0, boss: window.__game.boss ? [window.__game.boss.state, window.__game.boss.hp] : null, r: window.__result || null, rocks: window.__game.rocks.length})")
        if shots:
            if st['s'] == 'play' and st['lv'] == 0 and st['x'] > 2300 and 'l1' not in taken:
                pg.screenshot(path=os.path.join(HERE, "shot_level1.png")); taken.add('l1')
            if st['s'] == 'play' and st['lv'] == 1 and st['x'] > 2350 and 'l2' not in taken:
                pg.screenshot(path=os.path.join(HERE, "shot_level2.png")); taken.add('l2')
            if st['s'] == 'play' and st['lv'] == 2 and st['boss'] and st['boss'][0] == 'throw' and st['rocks'] >= 2 and st['boss'][1] <= 8 and 'l3' not in taken:
                pg.screenshot(path=os.path.join(HERE, "shot_level3_boss.png")); taken.add('l3')
        if st['r']:
            res = st['r']; break
        time.sleep(0.05 if shots else 0.25)
    time.sleep(0.5)
    pg.screenshot(path=os.path.join(HERE, "_end.png"))
    log = pg.evaluate("() => window.__deathLog || []")
    fish = pg.evaluate("() => window.__game.fish")
    b.close()
print(json.dumps({"result": res, "deaths_log": log, "fish": fish, "wall_sec": round(time.time() - t0, 1), "errors": errs, "shots": sorted(taken)}, ensure_ascii=False))
