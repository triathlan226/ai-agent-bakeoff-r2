from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import mean
from tempfile import gettempdir
from threading import Thread
import json
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
BASE = (OUT/'index.html').as_uri()
INPUT_SIZE={'width':1920,'height':1080}
TEMP = Path(gettempdir())
SCENES=[
    ('bridge', 454), ('lake', 480), ('forest', 713),
    ('south', 1165), ('lighthouse', 1191), ('east', 1480),
    ('tunnel_entry', 1645), ('tunnel', 1673), ('gorge', 1842),
]
def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def check_image(path,size):
    with Image.open(path).convert('RGB') as img:
        assert img.size==size,(path,img.size)
        assert min(ImageStat.Stat(img).stddev)>10,path

class Server(ThreadingHTTPServer):
    daemon_threads=True
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',args=['--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport=INPUT_SIZE,device_scale_factor=1)
    issues=[]
    def subscribe(item):
        item.on('pageerror',lambda error:issues.append(str(error)))
        item.on('console',lambda message:issues.append(message.text+' · '+message.location.get('url','')) if message.type=='error' else None)
    def state(item=page):
        return item.evaluate('window.__ride.snapshot()')
    def wait(item,predicate,timeout=25000):
        item.wait_for_function('()=>{const s=window.__ride.snapshot();return '+predicate+';}',timeout=timeout)
    def shot(item,name,scheduled=False):
        target=(TEMP/('r3-'+name+'.png')) if scheduled else (OUT/('shot_'+name+'.png'))
        item.screenshot(path=target,timeout=15000)
        if not scheduled:check_image(target,(1920,1080))
    subscribe(page)
    requests=[]
    page.on('request',lambda req:requests.append(req.url))
    page.goto(BASE+'?demo=1')
    page.wait_for_function('window.__ride?.ready')
    wait(page,'s.time>0.15 && s.phase==="play" && s.auto')
    assert state()['traffic']['count']==28
    wait(page,'s.traffic.redQueue>=2 && s.s>45 && s.s<60 && s.speed<.3')
    page.get_by_text('信義路口 · 紅燈',exact=False).wait_for()
    shot(page,'intersection')
    pnt=state()
    print('intersection',pnt['time'],pnt['speed'],pnt['traffic'],flush=True)
    wait(page,'s.time>=15.5 && s.checkpoints===1')
    page.keyboard.press('k')
    page.locator('#fps').wait_for()
    frame=page.evaluate('window.__ride.measure(10000)')
    stamps=frame['times']
    steps=[b-a for a,b in zip(stamps,stamps[1:])]
    intervals=[sum(1000*i<t-stamps[0]<=1000*(i+1) for t in stamps) for i in range(10)]
    frame_data={
       'viewport':frame['viewport'],
       'average_fps':round(1000/mean(steps),2),
       'minimum_fps':min(intervals),
       'minimum_instantaneous_fps':round(1000/max(steps),2),
       'one_second_fps':intervals,
       'seconds':round((stamps[-1]-stamps[0])/1000,4),
       'frame_intervals':len(steps),
       'quality':frame['quality'],
       'quality_history':frame['qualityHistory'],
       'renderer':frame['hardware'],
       'method':'在 Chromium 以 1920×1080、DPR 1 的前景視窗實際跑自動示範，用 requestAnimationFrame 記錄連續 10 秒。平均以畫格間隔計算，最低值取十個完整的一秒區間。另外列出最慢單格換算的 FPS。',
    }
    assert frame_data['viewport']==INPUT_SIZE and frame_data['seconds']>=10
    save('perf.json',frame_data)
    print('performance',frame_data,flush=True)
    page.keyboard.press('k')
    for name,distance in SCENES:
        wait(page,f's.s>{distance} && s.s<{distance+45} && s.lapProgress>{distance-2}',timeout=50000)
        shot(page,name,scheduled=True)
        if name=='lighthouse':shot(page,'day')
        if name in ('tunnel','gorge','forest'):print(name,round(state()['time'],2),state()['inTunnel'],flush=True)
    wait(page,'s.phase==="finished"',timeout=55000)
    result=page.evaluate('window.__result')
    snapshot=state()
    assert result['finished'] and result['checkpoints']==5
    assert snapshot['checkpointNames']==['台北 101','日月潭','阿里山','墾丁燈塔','太魯閣']
    assert snapshot['best']['finished'] and snapshot['pumps']>=1
    assert snapshot['minimumObservedTrafficGap']>=6.28,snapshot
    assert snapshot['atLeastOneRedQueue'] and all(url.startswith('file:') for url in requests)
    shot(page,'result')
    save('demo_result.json',result)
    evidence={
       'checkpoint_events':snapshot['events'],
       'traffic_count':snapshot['traffic']['count'],
       'minimum_observed_same_direction_gap':snapshot['minimumObservedTrafficGap'],
       'pumps_during_demo':snapshot['pumps'],
       'intersection_speed_kmh':round(pnt['speed']*3.6,2),
       'intersection_ai_stopped':pnt['traffic']['redQueue'],
       'offline_requests':requests,
    }
    print('finished',result,evidence,flush=True)

    page.goto(BASE)
    page.locator('#start').wait_for()
    assert '本機最佳' in page.locator('#menu-best').inner_text()
    shot(page,'menu_final',scheduled=True)
    page.locator('#open-help').click()
    page.locator('#help-screen').wait_for()
    page.keyboard.press('Escape')
    assert page.locator('#start-screen').is_visible()
    page.locator('#start').click()
    wait(page,'s.sound.enabled')
    page.keyboard.press('c')
    wait(page,'s.mode==="first"')
    page.keyboard.press('c')
    wait(page,'s.mode==="third"')
    page.keyboard.press('Escape')
    wait(page,'s.phase==="pause"')
    halted=state()['time']
    page.wait_for_timeout(400)
    assert state()['time']==halted
    page.locator('#resume').click()
    page.keyboard.press('t')
    page.keyboard.press('t')
    page.keyboard.press('t')
    page.keyboard.press('y')
    wait(page,'s.weather==="rain" && s.daylight>21')
    page.get_by_text('雨天',exact=True).wait_for()
    page.keyboard.down('ArrowUp')
    wait(page,'s.speed>5 && s.s>21 && s.s<37')
    shot(page,'night_rain')
    page.keyboard.up('ArrowUp')
    page.keyboard.press('y')
    wait(page,'s.weather==="fog"')
    page.keyboard.press('h')
    page.keyboard.down('ArrowUp')
    page.keyboard.down('ArrowRight')
    wait(page,'s.lean>.08')
    wait(page,'s.collisions>0',timeout=7000)
    page.keyboard.up('ArrowRight')
    page.keyboard.up('ArrowUp')
    checkpoint=state()
    page.keyboard.down('ArrowDown')
    wait(page,'s.speed<1.0')
    page.keyboard.up('ArrowDown')
    evidence['keyboard']=True
    evidence['pause_freezes_simulation']=True
    evidence['both_camera_modes']=True
    evidence['weather_cycle']=True
    evidence['audio_context']=checkpoint['sound']['context']
    evidence['collision_observed_with_keyboard']=checkpoint['collisions']
    page.close()

    mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
    subscribe(mobile)
    mobile.goto(BASE)
    mobile.locator('#start').click()
    mobile.locator('#touch').wait_for()
    assert mobile.evaluate('document.documentElement.scrollWidth === innerWidth')
    cdp=mobile.context.new_cdp_session(mobile)
    gas=mobile.locator('[data-touch=gas]').bounding_box()
    left=mobile.locator('[data-touch=left]').bounding_box()
    pt=lambda box,identifier:{'x':box['x']+box['width']/2,'y':box['y']+box['height']/2,'id':identifier}
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[pt(gas,1)]})
    wait(mobile,'s.speed>3')
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[pt(gas,1),pt(left,2)]})
    wait(mobile,'s.lean<-.06')
    shot(mobile,'mobile_final',scheduled=True)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    mobile.locator('#map-toggle').click()
    assert mobile.locator('#map-toggle').get_attribute('aria-pressed')=='true'
    evidence['multi_touch']=True
    evidence['mobile_map']=True
    mobile.close()

    gp=browser.new_page(viewport={'width':1240,'height':720})
    subscribe(gp)
    gp.add_init_script('''window.__testPad={connected:true,axes:[0,0],buttons:Array.from({length:16},()=>({value:0}))};Object.defineProperty(navigator,'getGamepads',{value:()=>[window.__testPad]});''')
    gp.goto(BASE)
    wait(gp,'s.gamepad')
    gp.evaluate('window.__testPad.buttons[0].value=1')
    wait(gp,'s.phase==="play"')
    gp.evaluate('window.__testPad.buttons[0].value=0')
    gp.evaluate('window.__testPad.buttons[7].value=.68')
    wait(gp,'s.speed>3.5')
    gp.evaluate('window.__testPad.axes[0]=.70')
    wait(gp,'s.lean>.07')
    gp.evaluate('window.__testPad.buttons[3].value=1')
    wait(gp,'s.mode==="first"')
    gp.evaluate('window.__testPad.buttons[9].value=1')
    wait(gp,'s.phase==="pause"')
    gp.evaluate('window.__testPad.buttons[13].value=1')
    wait(gp,'s.weather==="rain"')
    evidence['simulated_gamepad_api']=True
    gp.close()

    slow=browser.new_page(viewport={'width':1440,'height':860})
    subscribe(slow)
    slow.add_init_script('''const raf=window.requestAnimationFrame;window.requestAnimationFrame=callback=>raf(()=>setTimeout(()=>callback(performance.now()),24));''')
    slow.goto(BASE)
    slow.wait_for_function('window.__ride?.snapshot().quality.index>0',timeout=15000)
    evidence['adaptive_quality_under_simulated_delay']=state(slow)['quality']
    slow.close()

    http=Server(('127.0.0.1',0),partial(Handler,directory=str(OUT)))
    Thread(target=http.serve_forever,daemon=True).start()
    web=browser.new_page(viewport={'width':1100,'height':720})
    subscribe(web)
    web.goto(f'http://127.0.0.1:{http.server_port}/')
    web.locator('#start').click()
    wait(web,'s.phase==="play" && s.frames>=3')
    evidence['localhost_playable']=True
    web.close()
    http.shutdown();http.server_close()
    assert not issues,issues
    browser.close()

save('verification.json',evidence)
print('Browser checks passed.',flush=True)
