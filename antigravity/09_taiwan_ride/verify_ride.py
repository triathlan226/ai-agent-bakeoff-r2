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
    base_url = f"http://127.0.0.1:{port}/index.html"
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"],
        )

        # ===== PASS 1: 1920x1080 10s FPS Benchmark + Full ?demo=1 Run + shot_day + shot_result =====
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        page.goto(f"{base_url}?demo=1")
        page.wait_for_function("() => window.__gameApi && window.__gameApi.state().mode === 'playing'", timeout=20000)

        # Warm up 5.0s onto scenic coastal highway then capture shot_day.png
        time.sleep(5.0)
        page.screenshot(path=str(DIR / "shot_day.png"))
        print("Captured shot_day.png", page.evaluate("window.__gameApi.state()"))

        # 10-second 1920x1080 FPS measurement
        perf = page.evaluate("""() => new Promise(resolve => {
            const dts = [];
            const secFps = [];
            let framesInSec = 0;
            let last = performance.now();
            let secStart = last;
            const start = last;
            function tick(now) {
                dts.push(now - last);
                last = now;
                framesInSec++;
                if (now - secStart >= 1000) {
                    secFps.push(Number((framesInSec * 1000 / (now - secStart)).toFixed(2)));
                    framesInSec = 0;
                    secStart = now;
                }
                if (now - start >= 10000) {
                    const totalSec = (now - start) / 1000;
                    const avgFps = dts.length / totalSec;
                    const minFps = secFps.length ? Math.min(...secFps) : avgFps;
                    const maxFps = secFps.length ? Math.max(...secFps) : avgFps;
                    const st = window.__gameApi.state();
                    const cvs = document.querySelector('#canvas-wrap canvas');
                    resolve({
                        viewport: [window.innerWidth, window.innerHeight],
                        render_resolution: [cvs.width, cvs.height],
                        duration_seconds: Number(totalSec.toFixed(2)),
                        total_frames: dts.length,
                        avg_fps: Number(avgFps.toFixed(2)),
                        min_fps: Number(minFps.toFixed(2)),
                        max_fps: Number(maxFps.toFixed(2)),
                        per_second_fps: secFps,
                        quality_level: st.quality,
                        quality_idx: st.qualityIdx,
                    });
                    return;
                }
                requestAnimationFrame(tick);
            }
            requestAnimationFrame(tick);
        })""")
        (DIR / "perf.json").write_text(json.dumps(perf, indent=2, ensure_ascii=False), encoding="utf-8")
        print("PERF 1080p:", json.dumps(perf, ensure_ascii=False))

        # Continue waiting for full ?demo=1 finish (all 5 landmarks + return to Taipei start/finish)
        t0 = time.time()
        last_cp = -1
        result = None
        while time.time() - t0 < 150:
            st = page.evaluate("window.__gameApi.state()")
            if st["checkpoints"] != last_cp:
                last_cp = st["checkpoints"]
                print(f"  Demo progress: cp={last_cp}/5, roadU={st['roadU']}, elapsed={st['elapsed']}s, fuel={st['fuel']}%, col={st['collisions']}, red={st['redLights']}")
            res = page.evaluate("window.__result")
            if res is not None:
                time.sleep(0.4)
                page.screenshot(path=str(DIR / "shot_result.png"))
                result = res
                break
            time.sleep(0.5)

        if result is None:
            st = page.evaluate("window.__gameApi.state()")
            result = {
                "finished": False,
                "seconds": st["elapsed"],
                "checkpoints": st["checkpoints"],
                "collisions": st["collisions"],
                "redLights": st["redLights"],
                "timeout_state": st,
            }
            page.screenshot(path=str(DIR / "shot_result.png"))

        result["console_errors"] = list(errors)
        (DIR / "demo_result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print("DEMO RESULT:", json.dumps(result, ensure_ascii=False))
        page.close()

        # ===== PASS 2: Clean Scene Captures for shot_night_rain.png and shot_intersection.png =====
        page2 = browser.new_page(viewport={"width": 1440, "height": 900})
        page2.goto(f"{base_url}?demo=1")
        page2.wait_for_function("() => window.__gameApi && window.__gameApi.state().mode === 'playing'", timeout=20000)

        # Wait 4s so bike enters Taipei 101 / town stretch, switch to Night + Rain
        time.sleep(4.0)
        page2.evaluate("window.__gameApi.setEnv(21.5, 'rain')")
        time.sleep(1.2)
        page2.screenshot(path=str(DIR / "shot_night_rain.png"))
        print("Captured shot_night_rain.png")

        # Switch back to Day + Sunny and wait for fresh Red signal at Intersection 0 with queued traffic
        page2.evaluate("window.__gameApi.setEnv(14.5, 'sunny')")
        page2.evaluate("window.__gameApi.focusIntersection(0)")
        t_wait = time.time()
        saw_non_red = False
        while time.time() - t_wait < 24:
            sig = page2.evaluate("window.__gameApi.getIntersectionSignal(0)")
            if sig != "red":
                saw_non_red = True
            elif saw_non_red and sig == "red":
                time.sleep(2.6)  # safely inside 6.5s red phase so cars queue visibly
                break
            time.sleep(0.2)
        page2.screenshot(path=str(DIR / "shot_intersection.png"))
        print("Captured shot_intersection.png (signal:", page2.evaluate("window.__gameApi.getIntersectionSignal(0)"), ")")

        browser.close()

    httpd.shutdown()


if __name__ == "__main__":
    main()
