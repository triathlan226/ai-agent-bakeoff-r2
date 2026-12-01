# -*- coding: utf-8 -*-
"""產生 magpie_bike.svg：台灣藍鵲騎腳踏車（純 SVG + SMIL，無 JavaScript）。

物理設定（全部在此計算後寫成 SMIL 關鍵影格）：
- 循環長度 CYCLE = 4 秒
- 曲柄 2 圈 / 4 秒（每圈 2 秒）
- 齒比 2：後輪（與前輪）4 圈 / 4 秒
- 車輪外半徑 R = 56 px → 周長 2πR，4 秒前進 4·2πR = NEAR_W
- 近景（道路＋街屋）每 4 秒向左位移 NEAR_W（= 輪周長 × 轉數）
- 遠景（山與天際線）每 4 秒位移 NEAR_W/2 → 視差速度 0.5
- 雙腳：每 1/120 圈取樣一次反向運動學（兩節腿），以 linear 插值
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 800
CYCLE = 4.0
CRANK_PERIOD = 2.0          # 秒 / 圈
GEAR = 2.0                  # 車輪轉速 / 曲柄轉速
WHEEL_REVS = CYCLE / CRANK_PERIOD * GEAR   # 4 圈
R = 56.0                    # 車輪外半徑（含輪胎）
NEAR_W = WHEEL_REVS * 2 * math.pi * R       # 1407.43 px / 4 s
FAR_W = NEAR_W / 2

REAR = (430.0, 600.0)
FRONT = (690.0, 600.0)
GROUND_Y = REAR[1] + R      # 656
BB = (548.0, 612.0)          # 五通（曲柄中心）
CRANK_R = 22.0
HIP = (512.0, 478.0)         # 藍鵲髖關節（相對畫面固定）
L1, L2 = 84.0, 82.0          # 大腿、小腿（跗蹠）長
ANKLE_OFF = (-3.0, -7.0)     # 踝關節相對腳掌接觸點（踏板中心）
N_SAMPLES = 120              # 每圈取樣數


def f(v):
    return f"{v:.3f}".rstrip('0').rstrip('.')


def pedal_pos(theta):
    """theta: SVG 角度（度，順時針為正），0° 指向 +x。"""
    a = math.radians(theta)
    return BB[0] + CRANK_R * math.cos(a), BB[1] + CRANK_R * math.sin(a)


def ik(hip, target):
    """兩節腿反向運動學，膝蓋朝前（+x）。"""
    dx, dy = target[0] - hip[0], target[1] - hip[1]
    d = math.hypot(dx, dy)
    assert abs(L1 - L2) < d < L1 + L2, d
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(L1 * L1 - a * a, 0))
    mx, my = hip[0] + a * dx / d, hip[1] + a * dy / d
    # 兩個解：取 x 較大（膝蓋朝前）
    k1 = (mx + h * dy / d, my - h * dx / d)
    k2 = (mx - h * dy / d, my + h * dx / d)
    return k1 if k1[0] > k2[0] else k2


def leg_anim(theta0, prefix):
    """回傳 (thigh_d_values, shin_d_values, foot_translate_values)。"""
    thigh, shin, foot = [], [], []
    for i in range(N_SAMPLES + 1):
        th = theta0 + 360.0 * i / N_SAMPLES
        p = pedal_pos(th)
        ankle = (p[0] + ANKLE_OFF[0], p[1] + ANKLE_OFF[1])
        knee = ik(HIP, ankle)
        thigh.append(f"M{f(HIP[0])},{f(HIP[1])} L{f(knee[0])},{f(knee[1])}")
        shin.append(f"M{f(knee[0])},{f(knee[1])} L{f(ankle[0])},{f(ankle[1])}")
        foot.append(f"{f(p[0])},{f(p[1])}")
    return ";".join(thigh), ";".join(shin), ";".join(foot)


def anim(attr, values, dur, extra=""):
    return (f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" '
            f'calcMode="linear" values="{values}" {extra}/>')


def rot(cx, cy, dur, frm=0, to=360):
    return (f'<animateTransform attributeName="transform" type="rotate" '
            f'from="{frm} {f(cx)} {f(cy)}" to="{to} {f(cx)} {f(cy)}" dur="{dur}s" '
            f'repeatCount="indefinite"/>')


# ---------------------------------------------------------------- 背景元件
FONT = "'Noto Sans TC','Microsoft JhengHei',sans-serif"


def far_tile():
    """遠景單元（寬 FAR_W）：山稜、天際線、雲。內容為週期性，可無縫拼接。"""
    w = FAR_W
    s = []
    # 山（以週期函數產生，保證 x=0 與 x=w 銜接）
    pts = []
    n = 60
    for i in range(n + 1):
        x = w * i / n
        u = 2 * math.pi * i / n
        y = 380 - 70 * (0.5 + 0.5 * math.sin(u + 0.6)) - 35 * (0.5 + 0.5 * math.sin(3 * u + 1.3)) \
            - 12 * math.sin(7 * u)
        pts.append((x, y))
    d = f"M0,{H} " + " ".join(f"L{f(x)},{f(y)}" for x, y in pts) + f" L{f(w)},{H} Z"
    s.append(f'<path d="{d}" fill="#8fb3c9"/>')
    pts2 = []
    for i in range(n + 1):
        x = w * i / n
        u = 2 * math.pi * i / n
        y = 430 - 45 * (0.5 + 0.5 * math.sin(2 * u + 2.1)) - 18 * math.sin(5 * u + 0.4)
        pts2.append((x, y))
    d2 = f"M0,{H} " + " ".join(f"L{f(x)},{f(y)}" for x, y in pts2) + f" L{f(w)},{H} Z"
    s.append(f'<path d="{d2}" fill="#6f98b0"/>')
    # 天際線（遠方大樓）
    bx = [(30, 60, 120), (100, 40, 90), (150, 55, 150), (220, 35, 80), (330, 70, 110),
          (420, 45, 135), (480, 60, 95), (560, 40, 125), (620, 55, 85)]
    for x, bw, bh in bx:
        s.append(f'<rect x="{x}" y="{470 - bh}" width="{bw}" height="{bh + 20}" fill="#5b7f96"/>')
        for wy in range(470 - bh + 10, 470, 18):
            for wx in range(x + 6, x + bw - 8, 12):
                s.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="#7fa3b8"/>')
    # 高塔（竹節造型的地標高樓，簡化幾何，不使用任何商標）
    tx = 270
    s.append(f'<rect x="{tx - 4}" y="140" width="8" height="40" fill="#4d6f86"/>')
    for k in range(8):
        y0 = 180 + k * 34
        s.append(f'<path d="M{tx - 16},{y0 + 34} L{tx - 22},{y0} L{tx + 22},{y0} L{tx + 16},{y0 + 34} Z" fill="#4d6f86"/>')
    s.append(f'<rect x="{tx - 24}" y="452" width="48" height="40" fill="#4d6f86"/>')
    # 雲
    for cx, cy, sc in [(120, 120, 1.0), (470, 90, 1.3), (640, 160, 0.8)]:
        s.append(f'<g transform="translate({cx},{cy}) scale({sc})" fill="#ffffff" opacity="0.9">'
                 f'<ellipse cx="0" cy="0" rx="46" ry="18"/><ellipse cx="-24" cy="-10" rx="24" ry="18"/>'
                 f'<ellipse cx="18" cy="-14" rx="28" ry="22"/></g>')
    return "\n".join(s)


SHOPS = [  # (寬, 高, 牆色, 招牌底色, 招牌字)
    (170, 230, "#e8d3b0", "#c0392b", "早餐店"),
    (150, 260, "#d9c7c0", "#1e6f5c", "雜貨店"),
    (180, 210, "#f0e2c8", "#2c5aa0", "書局"),
    (160, 250, "#cfd8c4", "#d35400", "珍珠奶茶"),
    (150, 220, "#e6cfcf", "#8e44ad", "藥局"),
    (170, 240, "#dcd2bb", "#16a085", "機車行"),
]


def near_tile():
    """近景單元（寬 NEAR_W）：街屋騎樓、路燈、行道樹、紅綠燈、人行道與道路標線。"""
    w = NEAR_W
    s = []
    base = 600  # 騎樓地坪
    x = 0.0
    total = sum(sh[0] for sh in SHOPS)
    gap = (w - total) / len(SHOPS)
    for i, (sw, sh, wall, signc, txt) in enumerate(SHOPS):
        top = base - sh
        s.append(f'<g>')
        s.append(f'<rect x="{f(x)}" y="{top}" width="{sw}" height="{sh}" fill="{wall}" stroke="#a08c70" stroke-width="2"/>')
        # 樓上窗戶與鐵窗
        for wy in range(int(top) + 18, base - 110, 52):
            for wx in (x + 18, x + sw / 2 + 6):
                s.append(f'<rect x="{f(wx)}" y="{wy}" width="{f(sw / 2 - 30)}" height="34" fill="#9cc3d5" stroke="#6b6b6b" stroke-width="2"/>')
                for gx in range(1, 4):
                    xx = wx + (sw / 2 - 30) * gx / 4
                    s.append(f'<line x1="{f(xx)}" y1="{wy}" x2="{f(xx)}" y2="{wy + 34}" stroke="#6b6b6b" stroke-width="1.5"/>')
        # 冷氣機
        s.append(f'<rect x="{f(x + sw - 46)}" y="{top + 60}" width="30" height="20" fill="#f4f4f4" stroke="#999"/>')
        # 直式招牌
        s.append(f'<rect x="{f(x + sw - 26)}" y="{top + 96}" width="22" height="{len(txt) * 22 + 10}" rx="3" fill="{signc}"/>')
        for k, ch in enumerate(txt):
            s.append(f'<text x="{f(x + sw - 15)}" y="{top + 116 + k * 22}" font-size="17" font-family="{FONT}" font-weight="700" fill="#fff" text-anchor="middle">{ch}</text>')
        # 騎樓：橫式招牌、柱子、陰影
        s.append(f'<rect x="{f(x)}" y="{base - 108}" width="{sw}" height="30" fill="{signc}"/>')
        s.append(f'<text x="{f(x + sw / 2 - 8)}" y="{base - 86}" font-size="20" font-family="{FONT}" font-weight="700" fill="#fff" text-anchor="middle">{txt}</text>')
        s.append(f'<rect x="{f(x)}" y="{base - 78}" width="{sw}" height="78" fill="#5a4a3c" opacity="0.55"/>')
        s.append(f'<rect x="{f(x)}" y="{base - 78}" width="12" height="78" fill="#b9a68a"/>')
        s.append(f'<rect x="{f(x + sw - 12)}" y="{base - 78}" width="12" height="78" fill="#b9a68a"/>')
        s.append('</g>')
        # 間隔：行道樹 / 紅綠燈 / 路燈
        gx = x + sw + gap / 2
        if i % 3 == 0:
            s.append(f'<rect x="{f(gx - 5)}" y="{base - 120}" width="10" height="130" fill="#7a5230"/>')
            s.append(f'<circle cx="{f(gx)}" cy="{base - 140}" r="38" fill="#3f8f3f"/>'
                     f'<circle cx="{f(gx - 26)}" cy="{base - 120}" r="26" fill="#4ea24e"/>'
                     f'<circle cx="{f(gx + 24)}" cy="{base - 118}" r="28" fill="#358535"/>')
        elif i % 3 == 1:
            s.append(f'<rect x="{f(gx - 4)}" y="{base - 190}" width="8" height="200" fill="#555"/>')
            s.append(f'<rect x="{f(gx - 14)}" y="{base - 230}" width="28" height="70" rx="6" fill="#333"/>')
            for k, c in enumerate(("#e74c3c", "#f1c40f", "#2ecc71")):
                s.append(f'<circle cx="{f(gx)}" cy="{base - 218 + k * 22}" r="8" fill="{c}" opacity="{1 if k == 2 else 0.35}"/>')
        else:
            s.append(f'<rect x="{f(gx - 4)}" y="{base - 230}" width="8" height="240" fill="#6d6d6d"/>')
            s.append(f'<path d="M{f(gx)},{base - 230} q 20,-12 40,0" stroke="#6d6d6d" stroke-width="6" fill="none"/>')
            s.append(f'<ellipse cx="{f(gx + 42)}" cy="{base - 226}" rx="14" ry="6" fill="#fff6c8"/>')
        x += sw + gap
    # 電線（週期 w：兩端高度一致）
    s.append(f'<path d="M0,{base - 250} Q{f(w / 4)},{base - 220} {f(w / 2)},{base - 250} T{f(w)},{base - 250}" stroke="#333" stroke-width="2" fill="none"/>')
    # 人行道（紅磚）＋路緣石
    s.append(f'<rect x="0" y="{base}" width="{f(w)}" height="{GROUND_Y - base - 8}" fill="#c9805e"/>')
    nb = 32
    for k in range(nb):
        bx = w * k / nb
        s.append(f'<line x1="{f(bx)}" y1="{base}" x2="{f(bx)}" y2="{GROUND_Y - 8}" stroke="#a9654a" stroke-width="2"/>')
    s.append(f'<rect x="0" y="{GROUND_Y - 8}" width="{f(w)}" height="8" fill="#d8d8d8"/>')
    # 柏油路與白色虛線
    s.append(f'<rect x="0" y="{GROUND_Y}" width="{f(w)}" height="{H - GROUND_Y}" fill="#4a4a4f"/>')
    nd = 8
    for k in range(nd):
        dx = w * k / nd
        s.append(f'<rect x="{f(dx)}" y="{GROUND_Y + 70}" width="{f(w / nd * 0.5)}" height="8" fill="#f2f2f2"/>')
    # 路面紋理小點（週期性）
    for k in range(40):
        dx = (k * 97.31) % w
        dy = GROUND_Y + 12 + (k * 37) % 50
        s.append(f'<circle cx="{f(dx)}" cy="{dy}" r="1.6" fill="#5c5c62"/>')
    return "\n".join(s)


# ---------------------------------------------------------------- 車輪與車架
def wheel(cx, cy, wid):
    s = [f'<g id="{wid}">']
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R - 4}" fill="none" stroke="#222" stroke-width="8"/>')  # 輪胎
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R - 9}" fill="none" stroke="#b8bcc2" stroke-width="3"/>')  # 輪框
    s.append(f'<g id="{wid}_spokes">')
    for k in range(16):
        a = 2 * math.pi * k / 16
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{f(cx + (R - 10) * math.cos(a))}" y2="{f(cy + (R - 10) * math.sin(a))}" stroke="#9aa0a6" stroke-width="1.4"/>')
    # 輪框反光貼（可明顯看到轉動）
    s.append(f'<rect x="{cx - 5}" y="{cy - R + 12}" width="10" height="14" rx="2" fill="#f39c12"/>')
    s.append(rot(cx, cy, CYCLE / WHEEL_REVS))
    s.append('</g>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#555"/>')
    s.append('</g>')
    return "\n".join(s)


def crank(theta0, cid, color, pedal_id):
    """一側曲柄＋踏板。踏板反向旋轉保持水平；pedal_id 群組原點為踏板中心。"""
    px, py = BB[0] + CRANK_R, BB[1]
    s = [f'<g id="{cid}" transform="rotate({theta0} {BB[0]} {BB[1]})">',
         f'<g>',
         rot(BB[0], BB[1], CRANK_PERIOD, theta0 * 0, 360),
         f'<line x1="{BB[0]}" y1="{BB[1]}" x2="{px}" y2="{py}" stroke="{color}" stroke-width="6" stroke-linecap="round"/>',
         f'<g transform="translate({px},{py})"><g id="{pedal_id}">',
         f'<g><animateTransform attributeName="transform" type="rotate" from="{-theta0}" to="{-theta0 - 360}" dur="{CRANK_PERIOD}s" repeatCount="indefinite"/>',
         f'<rect x="-11" y="-3" width="22" height="6" rx="2" fill="#333"/>',
         f'<circle cx="0" cy="0" r="1.5" fill="#888"/>',
         '</g></g></g>',
         '</g></g>']
    return "\n".join(s)


def leg(theta0, side, dark):
    thigh_v, shin_v, foot_v = leg_anim(theta0, side)
    first_th = thigh_v.split(";")[0]
    first_sh = shin_v.split(";")[0]
    first_ft = foot_v.split(";")[0]
    blue = "#173f8a" if dark else "#1f56c3"
    red = "#a3161a" if dark else "#e0262b"
    s = [f'<g id="leg_{side}">']
    s.append(f'<path id="thigh_{side}" d="{first_th}" stroke="{blue}" stroke-width="20" stroke-linecap="round" fill="none">'
             + anim("d", thigh_v, CRANK_PERIOD) + '</path>')
    s.append(f'<path id="shin_{side}" d="{first_sh}" stroke="{red}" stroke-width="7" stroke-linecap="round" fill="none">'
             + anim("d", shin_v, CRANK_PERIOD) + '</path>')
    # 腳掌：群組原點 = 腳掌與踏板接觸中心
    s.append(f'<g id="foot_{side}" transform="translate({first_ft})">'
             f'<animateTransform attributeName="transform" type="translate" dur="{CRANK_PERIOD}s" repeatCount="indefinite" calcMode="linear" values="{foot_v}"/>'
             f'<path d="M{ANKLE_OFF[0]},{ANKLE_OFF[1]} L12,-2 M{ANKLE_OFF[0]},{ANKLE_OFF[1]} L7,1 M{ANKLE_OFF[0]},{ANKLE_OFF[1]} L-12,-1" '
             f'stroke="{red}" stroke-width="4.5" stroke-linecap="round" fill="none"/>'
             f'<circle cx="0" cy="-1" r="3.2" fill="{red}"/>'
             '</g>')
    s.append('</g>')
    return "\n".join(s)


def bike_frame():
    rx, ry = REAR
    fx, fy = FRONT
    bx, by = BB
    seat = (500, 486)
    head_top = (660, 478)
    head_bot = (668, 512)
    bar = (650, 452)
    col = "#e5332a"
    s = []
    s.append(f'<g id="frame" stroke="{col}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none">')
    s.append(f'<path d="M{rx},{ry} L{bx},{by} L{seat[0]},{seat[1] + 8} Z"/>')  # 後下叉＋座管＋後上叉
    s.append(f'<path d="M{seat[0]},{seat[1] + 8} L{head_top[0]},{head_top[1]} L{head_bot[0]},{head_bot[1]} L{bx},{by}"/>')
    s.append(f'<path d="M{head_bot[0]},{head_bot[1]} L{fx},{fy}" stroke="#bdc3c7"/>')  # 前叉
    s.append('</g>')
    # 座墊
    s.append(f'<path d="M{seat[0] - 26},{seat[1]} q 22,-10 50,-2 q 4,6 -4,8 l -42,2 q -8,-2 -4,-8 z" fill="#2c2c2c"/>')
    # 龍頭與把手
    s.append(f'<path d="M{head_top[0]},{head_top[1]} L{bar[0]},{bar[1]} l 26,-2 q 14,2 10,16" stroke="#7f8c8d" stroke-width="6" fill="none" stroke-linecap="round"/>')
    # 齒盤（鏈條以 stroke-dashoffset 動畫表現移動）
    chain_r = 14.0
    s.append(f'<circle cx="{bx}" cy="{by}" r="{chain_r}" fill="none" stroke="#666" stroke-width="4"/>')
    chain_len_per_cycle = (CYCLE / CRANK_PERIOD) * 2 * math.pi * chain_r
    dash = chain_len_per_cycle / 22
    s.append(f'<path d="M{rx},{ry - 7} L{bx},{by - chain_r} M{rx},{ry + 7} L{bx},{by + chain_r}" stroke="#444" stroke-width="2.5" '
             f'stroke-dasharray="{f(dash / 2)} {f(dash / 2)}" fill="none">'
             f'<animate attributeName="stroke-dashoffset" from="0" to="{f(chain_len_per_cycle)}" dur="{CYCLE}s" repeatCount="indefinite"/></path>')
    s.append(f'<circle cx="{rx}" cy="{ry}" r="8" fill="none" stroke="#666" stroke-width="3"/>')
    return "\n".join(s)


def magpie_body():
    """藍鵲身體（不含腿）：黑頭、紅嘴、黃眼、藍身、白端翅膀、尾羽另外繪製。"""
    s = []
    # 身體
    s.append('<g id="magpie_body">')
    s.append(f'<path d="M478,470 C470,430 520,385 575,372 C610,366 628,392 618,420 C604,462 560,494 512,496 C492,496 482,486 478,470 Z" fill="#1f56c3"/>')
    # 腹部較淺藍
    s.append(f'<path d="M520,490 C560,486 600,456 612,424 C600,450 566,476 520,490 Z" fill="#6f9be6"/>')
    # 翅膀（覆羽藍、飛羽黑底白端）＋伸向把手的「手」
    s.append(f'<path d="M548,398 C590,396 630,420 660,446 L652,456 C620,436 582,424 548,430 Z" fill="#183f99"/>')
    s.append(f'<path d="M500,420 C530,404 560,404 580,412 C560,440 520,460 488,462 Z" fill="#163c90"/>')
    for k in range(5):
        y = 440 + k * 5
        s.append(f'<path d="M{492 + k * 4},{y} l 26,-6 l 2,5 z" fill="#ffffff"/>')
    s.append('<path d="M650,450 q 10,-4 14,4 q -6,8 -14,4 z" fill="#0f2a66"/>')
    s.append('</g>')
    # 頭部（黑色）＋輕微點頭
    s.append('<g id="magpie_head">')
    s.append('<animateTransform attributeName="transform" type="translate" values="0,0;0,3;0,0;0,3;0,0" dur="4s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1"/>')
    s.append('<path d="M566,382 C560,350 584,326 614,328 C644,330 658,352 652,376 C646,396 616,404 590,400 Z" fill="#111"/>')
    # 頭頂一點白斑
    s.append('<ellipse cx="626" cy="334" rx="10" ry="4" fill="#e9eef8"/>')
    # 紅嘴
    s.append('<path d="M648,350 L690,362 L648,372 Z" fill="#e0262b"/>')
    s.append('<path d="M648,361 L688,362" stroke="#8c1014" stroke-width="1.5"/>')
    # 黃眼
    s.append('<circle cx="630" cy="352" r="7" fill="#f4d03f"/><circle cx="632" cy="352" r="3.4" fill="#111"/><circle cx="633" cy="350.5" r="1.2" fill="#fff"/>')
    # 安全帽（綠色，增加趣味）
    s.append('<path d="M578,346 C580,316 640,304 656,336 L652,342 C630,330 600,332 580,350 Z" fill="#27ae60"/>')
    s.append('<path d="M592,322 l 6,10 M612,316 l 4,12 M632,316 l 0,12" stroke="#1e8449" stroke-width="3"/>')
    s.append('</g>')
    return "\n".join(s)


def magpie_tail():
    """長尾羽：藍色羽軸、黑色次端帶、白色羽端；以 rotate 隨風擺動，羽尖另加二次擺動。"""
    base = (486, 462)
    s = [f'<g id="tail">',
         f'<animateTransform attributeName="transform" type="rotate" values="-3 {base[0]} {base[1]};5 {base[0]} {base[1]};-1 {base[0]} {base[1]};6 {base[0]} {base[1]};-3 {base[0]} {base[1]}" '
         f'keyTimes="0;0.25;0.5;0.75;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" dur="4s" repeatCount="indefinite"/>']
    feathers = [(-8, 230, 15), (-4, 270, 17), (0, 300, 18), (4, 255, 16), (8, 215, 14)]
    for ang, length, wid in feathers:
        # 羽毛沿 -x 方向，微向上
        s.append(f'<g transform="rotate({ang + 8} {base[0]} {base[1]})">')
        x0 = base[0]
        y0 = base[1]
        x1 = x0 - length
        s.append(f'<path d="M{x0},{y0 - 4} L{x1 + 40},{y0 - wid / 2} L{x1 + 40},{y0 + wid / 2} L{x0},{y0 + 4} Z" fill="#2a63cf"/>')
        s.append(f'<rect x="{x1 + 18}" y="{y0 - wid / 2}" width="22" height="{wid}" fill="#111"/>')
        s.append(f'<path d="M{x1 + 18},{y0 - wid / 2} L{x1 + 4},{y0 - wid / 2 + 2} Q{x1 - 4},{y0} {x1 + 4},{y0 + wid / 2 - 2} L{x1 + 18},{y0 + wid / 2} Z" fill="#ffffff" stroke="#d0d6e0" stroke-width="1"/>')
        s.append(f'<line x1="{x0}" y1="{y0}" x2="{x1 + 6}" y2="{y0}" stroke="#123a8a" stroke-width="1.2"/>')
        s.append('</g>')
    s.append('</g>')
    return "\n".join(s)


def build():
    far = far_tile()
    near = near_tile()
    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" id="root">')
    out.append('<title>台灣藍鵲騎腳踏車</title>')
    out.append(f'<desc>4 秒無縫循環。輪半徑 {R}px、每循環車輪 {WHEEL_REVS:g} 圈，近景位移 {NEAR_W:.3f}px = 輪周長×轉數；遠景位移 {FAR_W:.3f}px（視差 0.5）。</desc>')
    out.append('<defs>')
    out.append('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7ec8f0"/><stop offset="1" stop-color="#d9f0fb"/></linearGradient>')
    out.append(f'<g id="farTile">{far}</g>')
    out.append(f'<g id="nearTile">{near}</g>')
    out.append('</defs>')
    out.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    out.append('<circle cx="1050" cy="110" r="46" fill="#fff3b0" opacity="0.95"/>')
    # 遠景
    out.append('<g id="farLayer">')
    out.append(f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-FAR_W:.4f} 0" dur="{CYCLE}s" repeatCount="indefinite"/>')
    for k in range(4):
        out.append(f'<use href="#farTile" x="{k * FAR_W:.4f}"/>')
    out.append('</g>')
    # 近景
    out.append('<g id="nearLayer">')
    out.append(f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-NEAR_W:.4f} 0" dur="{CYCLE}s" repeatCount="indefinite"/>')
    for k in range(3):
        out.append(f'<use href="#nearTile" x="{k * NEAR_W:.4f}"/>')
    out.append('</g>')
    # 車影
    out.append(f'<ellipse cx="{(REAR[0] + FRONT[0]) / 2}" cy="{GROUND_Y + 3}" rx="190" ry="7" fill="#000" opacity="0.25"/>')
    # 遠側（左腳、左曲柄）
    out.append(crank(180, "crank_L", "#555", "pedal_L"))
    out.append(leg(180, "L", True))
    out.append(magpie_tail())
    out.append(wheel(*REAR, "wheel_rear"))
    out.append(wheel(*FRONT, "wheel_front"))
    out.append(bike_frame())
    out.append(magpie_body())
    # 近側（右腳、右曲柄）
    out.append(crank(0, "crank_R", "#9aa0a6", "pedal_R"))
    out.append(leg(0, "R", False))
    out.append(f'<circle cx="{BB[0]}" cy="{BB[1]}" r="5" fill="#ccc"/>')
    # 標題
    out.append(f'<text x="30" y="60" font-size="34" font-family="{FONT}" font-weight="900" fill="#0d2d6b">台灣藍鵲去兜風</text>')
    out.append('</svg>')
    svg = "\n".join(out)
    with open(os.path.join(HERE, "magpie_bike.svg"), "w", encoding="utf-8") as fp:
        fp.write(svg)
    print("NEAR_W", NEAR_W, "FAR_W", FAR_W, "bytes", len(svg))


if __name__ == "__main__":
    build()
