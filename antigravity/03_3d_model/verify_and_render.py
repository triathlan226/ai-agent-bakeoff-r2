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
    handler.log_message = lambda *args, **kwargs: None
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/viewer.html"
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        page.goto(url)
        page.wait_for_function("() => window.__viewerReady || window.__viewerError", timeout=20000)

        err = page.evaluate("window.__viewerError")
        if err:
            raise RuntimeError(f"GLTFLoader failed: {err}")

        stats = page.evaluate("window.__viewerReady")

        views = [
            ("front", "render_front.png"),
            ("side", "render_side.png"),
            ("top", "render_top.png"),
            ("iso", "render_45.png"),
        ]
        for vname, fname in views:
            page.evaluate("(v) => window.__setCameraView(v)", vname)
            time.sleep(0.25)
            page.screenshot(path=str(DIR / fname))
            print("Saved", fname)

        browser.close()

    httpd.shutdown()

    stats["three_js_version"] = "0.169.0"
    stats["glb_file_bytes"] = (DIR / "street_corner.glb").stat().st_size
    stats["triangles_under_100k"] = stats["totalTriangles"] < 100000
    stats["console_errors"] = errors
    stats["gltf_loader_verified"] = len(errors) == 0 and stats.get("ok", False)

    (DIR / "model_stats.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("MODEL STATS:", json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
