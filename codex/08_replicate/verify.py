from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
import numpy as np
import json

OUT=Path(__file__).resolve().parent
ref=OUT.parent/'materials'/'08_design'/'design_1440.png'
target=OUT/'index.html'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    errors=[]
    for width,height in [(1440,900),(390,844)]:
        page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1,has_touch=(width==390),is_mobile=(width==390))
        offline=[]
        page.route('**/*',lambda route: offline.append(route.request.url) or route.abort() if route.request.url.startswith(('http:','https:')) else route.continue_())
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(target.as_uri())
        page.evaluate('document.fonts.ready')
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        assert not offline
        page.screenshot(path=OUT/f'shot_{width}.png',full_page=True,animations='disabled')
        pos=page.evaluate('''() => Object.fromEntries(['.hero','.hero h1','.lead','.actions','.metrics','.features','.feature','.pricing','.plans','.plan','.plan.featured','.testimony','.site-footer'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return [s,[r.x,r.y,r.width,r.height]]}))''')
        print(width,pos)
        page.locator('button[data-panel=map]').click()
        assert page.get_by_role('dialog').is_visible()
        page.keyboard.press('Escape')
        page.locator('button[data-panel=tour]').click()
        assert page.get_by_role('dialog').locator('svg').is_visible()
        page.locator('dialog button.close').click()
        page.locator('[data-plan]').first.click()
        assert page.locator('#dialog-title').inner_text()=='輕旅帳'
        page.close()
    assert not errors,errors
    browser.close()

a=Image.open(ref).convert('RGB')
b=Image.open(OUT/'shot_1440.png').convert('RGB')
actual_size=b.size
assert a.width==b.width==1440
height=max(a.height,b.height)
def padded(image):
    frame=Image.new('RGB',(1440,height),'#f6f1e7')
    frame.paste(image,(0,0))
    return np.array(frame,dtype=np.int16)
rgb_a,rgb_b=padded(a),padded(b)
d=np.abs(rgb_a-rgb_b)
# Height mismatches count as fully incorrect pixels instead of favorable background padding.
if a.height!=b.height:
    d[min(a.height,b.height):]=255
# Red highlights amplified differences over a muted view of the original design.
base=rgb_a*.48+np.array([246,241,231])*.52
alpha=np.clip(d.max(axis=2)*4.0/255,0,1)[...,None]
diff=np.uint8(np.clip(base*(1-alpha)+np.array([235,59,86])*alpha,0,255))
Image.fromarray(diff).save(OUT/'diff_1440.png')
sections={'頁首':(0,104),'主視覺與統計':(104,779),'活動特色':(779,1277),'方案價格':(1277,1978),'評價與頁尾':(1978,height)}
def similarity(delta):
    return round((1-float(delta.mean())/255)*100,4)
m=Image.open(OUT/'shot_390.png')
assert m.width==390
result={
 'similarity_percent':similarity(d),
 'mean_absolute_rgb_error':round(float(d.mean()),4),
 'exact_pixel_percent':round(float((d.max(axis=2)==0).mean()*100),4),
 'within_rgb_8_percent':round(float((d.max(axis=2)<=8).mean()*100),4),
 'reference_dimensions':list(a.size),
 'desktop_dimensions':list(actual_size),
 'mobile_dimensions':list(m.size),
 'section_similarity_percent':{name:similarity(d[lo:hi]) for name,(lo,hi) in sections.items()},
 'method':'Chrome 1440 CSS px、DPR 1 全頁截圖。由左上對齊，不縮放、不裁切，以 100 ×（1 − RGB 三色通道平均絕對誤差 ÷ 255）量測。高度不等的部分以最大誤差計入。',
 'overlay':'在淡化的設計稿上以紅色標示差異，取同像素最大通道差放大四倍作疊色比例。',
 'font':'本機 Noto Sans TC，fallback 為微軟正黑體。',
 'validation':{'mobile_horizontal_overflow':False,'dialogs':True,'network_requests':0}
}
(OUT/'similarity.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(result)
