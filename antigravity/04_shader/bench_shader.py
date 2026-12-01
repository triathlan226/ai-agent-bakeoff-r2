import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

DIR = Path(__file__).resolve().parent


def main():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        page.goto((DIR / "aurora.html").as_uri())
        page.wait_for_selector("#glcanvas")

        # Warm-up 1.5s for adaptive resolution and shader pipeline
        time.sleep(1.5)

        # Move mouse slightly to test interaction
        page.mouse.move(1120, 360)

        # Measure real 10-second rAF performance inside the browser
        bench = page.evaluate("""() => new Promise(resolve => {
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
                    const minSecFps = secFps.length ? Math.min(...secFps) : avgFps;
                    const maxSecFps = secFps.length ? Math.max(...secFps) : avgFps;
                    const info = window.__shaderInfo ? window.__shaderInfo() : {};
                    resolve({
                        duration_seconds: Number(totalSec.toFixed(2)),
                        total_frames: dts.length,
                        avg_fps: Number(avgFps.toFixed(2)),
                        min_fps: Number(minSecFps.toFixed(2)),
                        max_fps: Number(maxSecFps.toFixed(2)),
                        per_second_fps: secFps,
                        ...info
                    });
                    return;
                }
                requestAnimationFrame(tick);
            }
            requestAnimationFrame(tick);
        })""")

        page.screenshot(path=str(DIR / "preview.png"))
        browser.close()

    bench["console_errors"] = errors
    (DIR / "fps.json").write_text(json.dumps(bench, indent=2, ensure_ascii=False), encoding="utf-8")
    print("FPS BENCHMARK:", json.dumps(bench, ensure_ascii=False))


if __name__ == "__main__":
    main()
