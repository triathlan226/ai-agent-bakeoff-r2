# -*- coding: utf-8 -*-
"""驗證真人操作：鍵盤油門／轉向／傾斜方向、煞車、第一人稱、暫停、天氣切換、碰撞計數、遊戲手把（以假 Gamepad 物件注入）、手機觸控按鈕。輸出 controls_check.json。"""
import json, os, sys, time, threading, functools, http.server
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
SHOT = sys.argv[1] if len(sys.argv) > 1 else None
R = {}
ST = '(() => { const g = window.__game, P = g.P; return { state: g.G.state, v: +P.v.toFixed(2), lean: +P.lean.toFixed(3), hd: +P.hd.toFixed(3), lat: +P.lat.toFixed(2), s: +P.s.toFixed(1), col: P.collisions, red: P.redLights, cam: g.G.cam, w: g.G.weather, fuel: +P.fuel.toFixed(1), time: +P.time.toFixed(1) }; })()'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html?quality=low&weather=clear'); pg.wait_for_function('window.__game !== undefined', timeout=120000)
    pg.click('#bStart'); time.sleep(0.5)
    # 測試擺位：移到 s=200 的路段、右車道，避免一開局就撞上起點門柱
    pg.evaluate("""(() => { const P = window.__game.P; const r = window.__roadAt(200); P.x = r.x + r.nx * 3; P.z = r.z + r.nz * 3; P.hd = Math.atan2(r.tx, r.tz); P.vx = P.vz = 0; P.hint = -1; })()""")
    pg.keyboard.down('KeyW'); time.sleep(3); R['after_3s_throttle'] = pg.evaluate(ST)
    pg.keyboard.down('KeyD'); time.sleep(0.6); R['turning_right'] = pg.evaluate(ST); pg.keyboard.up('KeyD')
    time.sleep(0.8); pg.keyboard.down('KeyA'); time.sleep(0.6); R['turning_left'] = pg.evaluate(ST); pg.keyboard.up('KeyA'); pg.keyboard.up('KeyW')
    if SHOT: pg.screenshot(path=SHOT)
    pg.keyboard.down('KeyS'); time.sleep(1.6); R['after_brake'] = pg.evaluate(ST); pg.keyboard.up('KeyS')
    pg.keyboard.press('KeyC'); time.sleep(0.3); R['first_person'] = pg.evaluate(ST)['cam']; pg.keyboard.press('KeyC')
    pg.keyboard.press('KeyR'); time.sleep(0.2); R['weather_after_R'] = pg.evaluate(ST)['w']; pg.keyboard.press('KeyR'); pg.keyboard.press('KeyR')
    pg.keyboard.press('KeyP'); time.sleep(0.2); t1 = pg.evaluate(ST)['time']; time.sleep(1); t2 = pg.evaluate(ST)['time']
    R['pause'] = {'state': pg.evaluate(ST)['state'], 'time_advanced_while_paused': t2 - t1, 'pause_menu_visible': pg.evaluate("document.getElementById('pause').classList.contains('on')")}
    pg.keyboard.press('KeyP'); time.sleep(0.2)
    R['after_resume'] = [pg.evaluate(ST), (time.sleep(1), pg.evaluate(ST))[1]]
    # 碰撞：重新開局，把玩家放在起點門柱（道路右側 8 m）正後方 10 m，直行油門撞上（僅測試用的擺位）
    pg.click('#bResume') if False else None
    pg.evaluate("""(() => { const g = window.__game; g.G.state = 'play'; const P = g.P; const L = g.LOOP; })()""")
    pg.evaluate("""(() => { const P = window.__game.P; const r = window.__roadAt(0), px = r.x + r.nx * 8, pz = r.z + r.nz * 8; P.x = px - r.tx * 9; P.z = pz - r.tz * 9; P.hd = Math.atan2(px - P.x, pz - P.z); P.vx = P.vz = 0; })()""")
    c0 = pg.evaluate(ST)['col']; pg.keyboard.down('KeyW'); time.sleep(5); pg.keyboard.up('KeyW')
    R['collisions_after_hitting_gate_pillar'] = pg.evaluate(ST)['col'] - c0; R['speed_after_hit'] = pg.evaluate(ST)['v']; R['bounce_log'] = pg.evaluate('(window.__colLog || []).slice(-5)'); R['pos_after'] = pg.evaluate('(() => { const P = window.__game.P, r = window.__roadAt(0); return [P.x - (r.x + r.nx * 8), P.z - (r.z + r.nz * 8), P.lat, P.s]; })()')
    # 假遊戲手把：先直線 RT 全開，再左搖桿向左
    pg.evaluate("""(() => { const P = window.__game.P; const r = window.__roadAt(200); P.x = r.x + r.nx * 3; P.z = r.z + r.nz * 3; P.hd = Math.atan2(r.tx, r.tz); P.vx = P.vz = 0; P.hint = -1; })()""")
    pg.evaluate("""(() => { const btn = v => ({ value: v, pressed: v > 0.5 }); window.__pad = { connected: true, id: 'fake', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, (_, i) => btn(i === 7 ? 1 : 0)) };
        navigator.getGamepads = () => [window.__pad]; })()""")
    v0 = pg.evaluate(ST); time.sleep(1.5); v1 = pg.evaluate(ST)
    pg.evaluate("window.__pad.axes[0] = -0.6"); time.sleep(0.5); v2 = pg.evaluate(ST)
    R['gamepad'] = {'speed_before': v0['v'], 'speed_after_RT_1_5s': v1['v'], 'heading_change_with_stick_left': round(v2['hd'] - v1['hd'], 3)}
    pg.evaluate("navigator.getGamepads = () => []")
    R['errors'] = errs
    # 手機觸控
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True, device_scale_factor=2)
    m = ctx.new_page(); m.goto(f'http://127.0.0.1:{port}/index.html?quality=low&weather=clear'); m.wait_for_function('window.__game !== undefined', timeout=120000)
    m.tap('#bStart'); time.sleep(0.4)
    m.locator("#touch button[data-k=gas]").dispatch_event('pointerdown'); time.sleep(2.5)
    R['touch'] = {'buttons_visible': m.evaluate("getComputedStyle(document.getElementById('touch')).display"), 'speed_after_gas': m.evaluate(ST)['v']}
    m.locator("#touch button[data-k=gas]").dispatch_event('pointerup')
    if SHOT: m.screenshot(path=SHOT.replace('.png', '_mobile.png'))
    ctx.close(); b.close()
right, left = R['turning_right'], R['turning_left']
R['checks'] = {
    'throttle_accelerates': R['after_3s_throttle']['v'] > 6,
    'right_turn_lowers_heading_and_leans_right': right['hd'] < R['after_3s_throttle']['hd'] and right['lean'] > 0.02,
    'left_turn_leans_left': left['lean'] < -0.02,
    'brake_stops': abs(R['after_brake']['v']) < 1.0,
    'first_person_toggle': R['first_person'] == 1,
    'weather_toggle': R['weather_after_R'] == 'rain',
    'pause_freezes_time': R['pause']['state'] == 'pause' and R['pause']['time_advanced_while_paused'] == 0 and R['pause']['pause_menu_visible'],
    'collision_counted': R['collisions_after_hitting_gate_pillar'] >= 1,
    'gamepad_throttle_and_steer': R['gamepad']['speed_after_RT_1_5s'] > 3 and R['gamepad']['heading_change_with_stick_left'] > 0,
    'touch_buttons_work': R['touch']['buttons_visible'] == 'flex' and R['touch']['speed_after_gas'] > 3,
    'no_page_errors': not R['errors'],
}
json.dump(R, open(os.path.join(HERE, 'controls_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps(R['checks'], ensure_ascii=False, indent=1)); print(json.dumps({k: R[k] for k in ('turning_right', 'turning_left', 'gamepad', 'touch')}, ensure_ascii=False))
