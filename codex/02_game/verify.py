from pathlib import Path
import json
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width': 1220, 'height': 850})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto((OUT/'game.html').as_uri()+'?autoplay=1')
    captures = [
        ("s.level===1 && s.x>275", 'shot_level1.png'),
        ("s.level===2 && s.x>270", 'shot_level2.png'),
        ("s.level===3 && s.bossHP>0 && s.bossHP<7", 'shot_level3_boss.png'),
    ]
    for condition, filename in captures:
        page.wait_for_function("()=>{const s=window.__status();return "+condition+"}", timeout=40000)
        page.screenshot(path=OUT/filename)
    page.wait_for_function('()=>window.__result',timeout=45000)
    result = page.evaluate('window.__result')
    assert result['cleared'] and not errors, (result, errors)
    assert page.locator('#panel').is_visible()
    first = page.evaluate("JSON.parse(localStorage.getItem('石虎尋光紀錄'))")
    assert first['seconds'] == result['seconds']
    page.goto((OUT/'game.html').as_uri())
    assert '最佳紀錄' in page.locator('#best').inner_text()
    page.keyboard.down('ArrowRight')
    page.wait_for_function('window.__status().x > 100')
    page.keyboard.up('ArrowRight')
    page.keyboard.press('Space')
    page.wait_for_function('window.__status().y < 410')
    page.keyboard.press('p')
    assert page.evaluate('window.__status().paused')
    page.locator('#again').click()
    assert not page.evaluate('window.__status().paused')
    page.locator('#sound').click()
    assert page.locator('#sound').get_attribute('aria-pressed') == 'true'
    mobile = browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
    mobile.goto((OUT/'game.html').as_uri())
    assert mobile.locator('#touch').is_visible()
    button=mobile.locator('[data-key=right]').bounding_box()
    cdp=mobile.context.new_cdp_session(mobile)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':button['x']+15,'y':button['y']+15}]})
    mobile.wait_for_function('window.__status().x > 95',timeout=3000)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    assert not errors, errors
    browser.close()
(OUT/'autoplay_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(result)
