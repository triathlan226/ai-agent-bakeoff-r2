import functools
import http.server
import json
import socketserver
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

DIR = Path(__file__).resolve().parent


def start_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DIR))
    # Suppress noisy logs
    handler.log_message = lambda *args, **kwargs: None
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/game.html?autoplay=1"
    errors = []
    shots = {1: False, 2: False, 3: False}

    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 1120, "height": 680})
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        page.goto(url)
        page.wait_for_selector("canvas")

        t0 = time.time()
        result = None
        while time.time() - t0 < 120:
            st = page.evaluate("window.__gameState && window.__gameState()")
            res = page.evaluate("window.__result")
            if st and st["mode"] == "playing":
                lv = st["level"]
                px = st["playerX"]
                if lv == 1 and not shots[1] and px >= 420:
                    page.screenshot(path=str(DIR / "shot_level1.png"))
                    shots[1] = True
                    print("Captured shot_level1.png", st)
                elif lv == 2 and not shots[2] and px >= 420:
                    page.screenshot(path=str(DIR / "shot_level2.png"))
                    shots[2] = True
                    print("Captured shot_level2.png", st)
                elif lv == 3 and not shots[3] and px >= 450:
                    page.screenshot(path=str(DIR / "shot_level3_boss.png"))
                    shots[3] = True
                    print("Captured shot_level3_boss.png", st)
            if res is not None:
                # Wait a brief moment so victory overlay renders
                time.sleep(0.3)
                page.screenshot(path=str(DIR / "shot_victory.png"))
                result = res
                break
            time.sleep(0.15)

        ls_rec = page.evaluate("localStorage.getItem('leopard_cat_best_v1')")
        browser.close()

    httpd.shutdown()
    assert result is not None, "Timed out waiting for __result"
    result_out = {
        **result,
        "localStorage_record": json.loads(ls_rec) if ls_rec else None,
        "shots_captured": shots,
        "console_errors": errors,
    }
    (DIR / "autoplay_result.json").write_text(
        json.dumps(result_out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("AUTOPLAY RESULT:", json.dumps(result_out, ensure_ascii=False))


if __name__ == "__main__":
    main()
