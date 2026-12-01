import os, time, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
url="file:///"+os.path.join(HERE,"game.html").replace("\\","/")
SP=os.environ.get("SP", HERE)
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    # 手機觸控
    ctx=b.new_context(viewport={"width":844,"height":390},has_touch=True,is_mobile=True)
    pg=ctx.new_page(); pg.goto(url); time.sleep(0.5)
    vis=pg.evaluate("getComputedStyle(document.getElementById('touch')).display")
    pg.tap("button[data-k=jump]"); time.sleep(0.3)
    st1=pg.evaluate("window.__game.state")
    pg.locator("button[data-k=right]").dispatch_event("pointerdown"); time.sleep(1.0)
    x1=pg.evaluate("window.__game.player.x")
    pg.locator("button[data-k=right]").dispatch_event("pointerup")
    pg.tap("#pauseBtn"); time.sleep(0.2); paused=pg.evaluate("window.__game.paused")
    pg.screenshot(path=SP+"/touch.png")
    ctx.close()
    # 鍵盤
    pg=b.new_page(viewport={"width":960,"height":544}); pg.goto(url); time.sleep(0.3)
    pg.keyboard.press("Enter"); time.sleep(0.3)
    pg.keyboard.down("ArrowRight"); time.sleep(0.8); pg.keyboard.up("ArrowRight")
    xk=pg.evaluate("window.__game.player.x")
    pg.keyboard.press("p"); f1=pg.evaluate("window.__game.playFrames"); time.sleep(0.5); f2=pg.evaluate("window.__game.playFrames")
    pg.keyboard.press("p")
    # localStorage 持久化：寫入後重新整理標題畫面
    pg.evaluate("localStorage.setItem('shihu_best_v1', JSON.stringify({seconds:65.92,deaths:0,fish:14,date:'2026-12-01'}))")
    pg.reload(); time.sleep(0.5)
    best=pg.evaluate("window.__game.best")
    pg.screenshot(path=SP+"/title.png")
    b.close()
print(json.dumps(dict(touch_display=vis, state_after_tap=st1, moved_by_touch=x1, paused_by_btn=paused, moved_by_key=xk, frames_while_paused=f2-f1, best_after_reload=best),ensure_ascii=False))
