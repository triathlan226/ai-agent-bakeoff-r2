from pathlib import Path
import json
from statistics import mean
from playwright.sync_api import sync_playwright
from PIL import Image, ImageStat

OUT=Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((OUT/'aurora.html').as_uri())
    assert page.evaluate('window.__aurora.ready'), page.evaluate('window.__aurora.error')
    page.wait_for_function('window.__aurora.state().count>7')
    page.mouse.move(1400,150)
    page.wait_for_function('window.__aurora.state().px>.69 && window.__aurora.state().py>.80')
    page.mouse.move(1140,170)
    page.wait_for_function('window.__aurora.state().count>90 && performance.now()-window.__aurora.state().settledAt>1100')
    data=page.evaluate('window.__aurora.measure(10000)')
    page.screenshot(path=OUT/'preview.png')
    assert page.locator('#fps').inner_text().endswith('FPS')
    assert not errors,errors
    browser.close()
times=data['times']
deltas=[b-a for a,b in zip(times,times[1:])]
buckets=[sum(1000*i<t-times[0]<=1000*(i+1) for t in times) for i in range(10)]
img=Image.open(OUT/'preview.png').convert('RGB')
assert img.size==(1920,1080)
assert min(ImageStat.Stat(img.crop((500,200,1400,850))).stddev)>10
metrics={'viewport':{'width':1920,'height':1080},'render_resolution':{'width':data['width'],'height':data['height']},'scale':data['scale'],'seconds':round((times[-1]-times[0])/1000,3),'frames':len(deltas),'average_fps':round(1000/mean(deltas),2),'minimum_fps':min(buckets),'minimum_instantaneous_fps':round(1000/max(deltas),2),'one_second_buckets':buckets,'renderer':data['hardware'],'resolution_history':data['scaleHistory'],'method':'解析度穩定後以 Chrome requestAnimationFrame 記錄連續 10 秒，最低 FPS 取 10 個一秒區間的最少更新數，另記最大單格間隔換算值。'}
assert metrics['seconds']>=10
(OUT/'fps.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
print(metrics)
