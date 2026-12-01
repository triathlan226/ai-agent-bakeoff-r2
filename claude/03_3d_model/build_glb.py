# -*- coding: utf-8 -*-
"""以程式建模「台灣街角」並輸出 glTF 2.0 二進位檔 street_corner.glb。

座標：公尺；Y 軸向上；+Z 朝向馬路（正面視角由 +Z 往 -Z 看）；+X 沿人行道向右。
不使用任何生成式模型；所有幾何由本檔數學函式產生，「郵」字貼圖以 Noto Sans TC 字型即時繪製。
"""
import io, json, math, os, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))


# ======================================================== 幾何工具
class Geo:
    def __init__(self):
        self.p, self.n, self.uv, self.i = [], [], [], []

    def add(self, p, n, uv=(0.0, 0.0)):
        self.p.append(p); self.n.append(n); self.uv.append(uv)
        return len(self.p) - 1

    def tri(self, a, b, c):
        self.i += [a, b, c]

    def merge(self, g):
        off = len(self.p)
        self.p += g.p; self.n += g.n; self.uv += g.uv
        self.i += [k + off for k in g.i]
        return self

    def transform(self, M):
        M = np.asarray(M, dtype=float)
        P = np.c_[np.asarray(self.p, float), np.ones(len(self.p))] @ M.T
        N = np.asarray(self.n, float) @ np.linalg.inv(M[:3, :3])
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        self.p = [tuple(v) for v in P[:, :3]]
        self.n = [tuple(v) for v in N]
        return self

    def flat_tri(self, a, b, c, uv=((0, 0), (1, 0), (0, 1))):
        a, b, c = map(np.asarray, (a, b, c))
        nn = np.cross(b - a, c - a); L = np.linalg.norm(nn)
        if L < 1e-12:
            return
        nn = tuple(nn / L)
        ia = self.add(tuple(a), nn, uv[0]); ib = self.add(tuple(b), nn, uv[1]); ic = self.add(tuple(c), nn, uv[2])
        self.tri(ia, ib, ic)

    def flat_quad(self, a, b, c, d):
        """a-b-c-d 逆時針（由外向內看）"""
        self.flat_tri(a, b, c, ((0, 0), (1, 0), (1, 1)))
        self.flat_tri(a, c, d, ((0, 0), (1, 1), (0, 1)))


def T(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M


def Rx(a):
    c, s = math.cos(a), math.sin(a); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M


def Ry(a):
    c, s = math.cos(a), math.sin(a); M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M


def Rz(a):
    c, s = math.cos(a), math.sin(a); M = np.eye(4); M[0:2, 0:2] = [[c, -s], [s, c]]; return M


def S(x, y, z):
    return np.diag([x, y, z, 1.0])


def box(w, h, d, cx=0, cy=0, cz=0):
    g = Geo(); x0, x1 = cx - w / 2, cx + w / 2; y0, y1 = cy - h / 2, cy + h / 2; z0, z1 = cz - d / 2, cz + d / 2
    v = lambda x, y, z: (x, y, z)
    g.flat_quad(v(x0, y0, z1), v(x1, y0, z1), v(x1, y1, z1), v(x0, y1, z1))  # +z
    g.flat_quad(v(x1, y0, z0), v(x0, y0, z0), v(x0, y1, z0), v(x1, y1, z0))  # -z
    g.flat_quad(v(x1, y0, z1), v(x1, y0, z0), v(x1, y1, z0), v(x1, y1, z1))  # +x
    g.flat_quad(v(x0, y0, z0), v(x0, y0, z1), v(x0, y1, z1), v(x0, y1, z0))  # -x
    g.flat_quad(v(x0, y1, z1), v(x1, y1, z1), v(x1, y1, z0), v(x0, y1, z0))  # +y
    g.flat_quad(v(x0, y0, z0), v(x1, y0, z0), v(x1, y0, z1), v(x0, y0, z1))  # -y
    return g


def lathe(profile, seg=32, smooth_deg=35.0, a0=0.0, a1=2 * math.pi):
    """繞 Y 軸旋轉剖面 [(r,y),...]；剖面轉角大於 smooth_deg 時保留硬邊。"""
    g = Geo(); pts = [np.array(p, float) for p in profile]
    nseg = len(pts) - 1
    segn = []
    for k in range(nseg):
        d = pts[k + 1] - pts[k]; L = np.linalg.norm(d)
        segn.append(np.array([d[1], -d[0]]) / (L if L > 0 else 1))  # 剖面平面內，朝外
    full = abs(a1 - a0 - 2 * math.pi) < 1e-9
    cols = seg + (0 if full else 1)
    for k in range(nseg):
        nA = segn[k].copy(); nB = segn[k].copy()
        if k > 0 and np.degrees(math.acos(np.clip(segn[k] @ segn[k - 1], -1, 1))) < smooth_deg:
            nA = segn[k] + segn[k - 1]; nA /= np.linalg.norm(nA)
        if k < nseg - 1 and np.degrees(math.acos(np.clip(segn[k] @ segn[k + 1], -1, 1))) < smooth_deg:
            nB = segn[k] + segn[k + 1]; nB /= np.linalg.norm(nB)
        base = len(g.p)
        for j in range(cols):
            a = a0 + (a1 - a0) * j / seg
            c, s = math.cos(a), math.sin(a)
            for (r, y), nn in ((pts[k], nA), (pts[k + 1], nB)):
                g.add((r * c, y, r * s), (nn[0] * c, nn[1], nn[0] * s), (j / seg, k / nseg))
        for j in range(seg):
            j2 = (j + 1) % cols if full else j + 1
            a, b, c2, d = base + 2 * j, base + 2 * j + 1, base + 2 * j2 + 1, base + 2 * j2
            g.tri(a, b, c2); g.tri(a, c2, d)
    # 修正環繞方向：確保法向朝外（以第一個三角形檢查）
    fix_winding(g)
    return g


def fix_winding(g):
    P = np.asarray(g.p); N = np.asarray(g.n); I = np.asarray(g.i).reshape(-1, 3)
    if len(I) == 0:
        return
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    vn = N[I[:, 0]] + N[I[:, 1]] + N[I[:, 2]]
    flip = (fn * vn).sum(1) < 0
    I[flip] = I[flip][:, [0, 2, 1]]
    g.i = I.reshape(-1).tolist()


def cylinder(r, h, seg=24, r2=None, caps=True):
    r2 = r if r2 is None else r2
    prof = ([(0, 0)] if caps else []) + [(r, 0), (r2, h)] + ([(0, h)] if caps else [])
    return lathe(prof, seg)


def torus(R, r, s1=48, s2=16):
    g = Geo()
    for i in range(s1 + 1):
        u = 2 * math.pi * i / s1
        for j in range(s2 + 1):
            v = 2 * math.pi * j / s2
            n = (math.cos(v) * math.cos(u), math.sin(v), math.cos(v) * math.sin(u))
            p = ((R + r * math.cos(v)) * math.cos(u), r * math.sin(v), (R + r * math.cos(v)) * math.sin(u))
            g.add(p, n, (i / s1, j / s2))
    for i in range(s1):
        for j in range(s2):
            a = i * (s2 + 1) + j; b = (i + 1) * (s2 + 1) + j
            g.tri(a, b, b + 1); g.tri(a, b + 1, a + 1)
    fix_winding(g)
    return g


def sphere(r, seg=24, rings=16, sy=1.0):
    prof = [(r * math.sin(math.pi * k / rings), -r * sy * math.cos(math.pi * k / rings)) for k in range(rings + 1)]
    return lathe(prof, seg, smooth_deg=60)


def ear_clip(poly):
    """簡單多邊形三角化（逆時針頂點）。"""
    pts = [np.array(p, float) for p in poly]
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    idx = list(range(len(pts)))
    if area < 0:
        idx.reverse()
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts[i0], pts[i1], pts[i2]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = pts[j]
                d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
                d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
                if d1 >= 0 and d2 >= 0 and d3 >= 0:
                    ok = False; break
            if ok:
                tris.append((i0, i1, i2)); idx.pop(k); break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def extrude(poly, depth, bevel_smooth=False):
    """XY 平面多邊形沿 Z 擠出（置中於 z=0）。"""
    g = Geo(); z0, z1 = -depth / 2, depth / 2
    tris = ear_clip(poly)
    for a, b, c in tris:
        A, B, C = poly[a], poly[b], poly[c]
        g.flat_tri((*A, z1), (*B, z1), (*C, z1))
        g.flat_tri((*A, z0), (*C, z0), (*B, z0))
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    for i in range(n):
        A, B = poly[i], poly[(i + 1) % n]
        if area > 0:
            g.flat_quad((*A, z0), (*B, z0), (*B, z1), (*A, z1))
        else:
            g.flat_quad((*B, z0), (*A, z0), (*A, z1), (*B, z1))
    return g


def fix_winding_outward(g):
    """擠出體：flat 法向由三角形本身決定，這裡只確認面向外（以幾何中心判斷）。"""
    P = np.asarray(g.p); I = np.asarray(g.i).reshape(-1, 3); N = np.asarray(g.n)
    c = P.mean(0)
    cen = (P[I[:, 0]] + P[I[:, 1]] + P[I[:, 2]]) / 3
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    # 對 flat 面：若面法向與（面中心-幾何中心）反向且 |z| 側面以外者，翻轉
    flip = (fn * (cen - c)).sum(1) < 0
    for t in np.where(flip)[0]:
        a, b, cc = I[t]
        I[t] = [a, cc, b]
        for k in (a, b, cc):
            N[k] = -N[k]
    g.i = I.reshape(-1).tolist(); g.n = [tuple(v) for v in N]


def rounded_rect(w, h, r, n=6, cx=0, cy=0):
    pts = []
    for (qx, qy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + qx + r * math.cos(a), cy + qy + r * math.sin(a)))
    return pts


def quad_decal(w, h):
    g = Geo(); n = (0, 0, 1)
    a = g.add((-w / 2, -h / 2, 0), n, (0, 1)); b = g.add((w / 2, -h / 2, 0), n, (1, 1))
    c = g.add((w / 2, h / 2, 0), n, (1, 0)); d = g.add((-w / 2, h / 2, 0), n, (0, 0))
    g.tri(a, b, c); g.tri(a, c, d)
    return g


# ======================================================== 場景圖
class Node:
    def __init__(self, name, zh, geo=None, mat=None, t=(0, 0, 0), r=None, children=None):
        self.name, self.zh, self.geo, self.mat, self.t, self.r = name, zh, geo, mat, t, r
        self.children = children or []


MATS = {}


def mat(name, color, metallic=0.0, rough=0.6, emissive=None, tex=None, alpha_mask=False, double=False):
    MATS[name] = dict(color=color, metallic=metallic, rough=rough, emissive=emissive, tex=tex, alpha_mask=alpha_mask, double=double)
    return name


def hexc(h, a=1.0):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [a]


def srgb_to_lin(c):
    return [((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c[:3]] + [c[3]]


def C(h, a=1.0):
    return srgb_to_lin(hexc(h, a))


mat('green_paint', C('#1d7a3e'), 0.3, 0.45)
mat('red_paint', C('#c8202a'), 0.3, 0.45)
mat('dark_slot', C('#1b1b1b'), 0.2, 0.7)
mat('steel', C('#b9bec4'), 0.9, 0.3)
mat('dark_steel', C('#3a3d42'), 0.8, 0.45)
mat('rubber', C('#1a1a1a'), 0.0, 0.9)
mat('scooter_paint', C('#f2f2ee'), 0.1, 0.35)
mat('scooter_accent', C('#2b6cb0'), 0.2, 0.35)
mat('seat_leather', C('#2a2522'), 0.0, 0.75)
mat('chrome', C('#e6e8ea'), 1.0, 0.12)
mat('headlight', C('#fffbe8'), 0.0, 0.1, emissive=[1.0, 0.95, 0.8])
mat('taillight', C('#d61f1f'), 0.0, 0.25, emissive=[0.8, 0.05, 0.05])
mat('plate_white', C('#f4f4f4'), 0.0, 0.5)
mat('lamp_pole', C('#5d6670'), 0.7, 0.4)
mat('lamp_glass', C('#fff6d5'), 0.0, 0.15, emissive=[1.0, 0.9, 0.6])
mat('concrete', C('#b4b1aa'), 0.0, 0.9)
mat('tile_a', C('#b6765a'), 0.0, 0.85)
mat('tile_b', C('#9e6249'), 0.0, 0.85)
mat('asphalt', C('#3d3d42'), 0.0, 0.95)
mat('curb_paint', C('#d9d4c8'), 0.0, 0.8)
mat('road_line', C('#f0c419'), 0.0, 0.7)
mat('yu_label', [1, 1, 1, 1], 0.0, 0.5, tex='yu', alpha_mask=True)
mat('mirror_glass', C('#9fb7c9'), 0.9, 0.05)


def make_yu_texture():
    S_ = 256
    im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    font = None
    for fp in ('C:/Windows/Fonts/NotoSansTC-VF.ttf', 'C:/Windows/Fonts/msjhbd.ttc'):
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, 200)
                try:
                    font.set_variation_by_name('Bold')
                except Exception:
                    pass
                break
            except Exception:
                continue
    bb = dr.textbbox((0, 0), '郵', font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    dr.text(((S_ - w) / 2 - bb[0], (S_ - h) / 2 - bb[1]), '郵', font=font, fill=(255, 255, 255, 255))
    buf = io.BytesIO(); im.save(buf, 'PNG')
    im.save(os.path.join(HERE, 'tex_yu.png'))
    return buf.getvalue()


# ---------------- 郵筒（高 1.20 m）
def mailbox(name, zh, paint, x, z):
    W, D = 0.50, 0.44
    ped_h, body_h = 0.20, 0.75
    R_top = W / 2
    top_y = ped_h + body_h
    parts = []
    parts.append(Node(f'{name}_Pedestal', '底座', box(0.42, ped_h, 0.38, 0, ped_h / 2, 0), 'dark_steel'))
    parts.append(Node(f'{name}_Body', '筒身', box(W, body_h, D, 0, ped_h + body_h / 2, 0), paint))
    # 圓弧頂：半圓柱，軸沿 Z（略寬於筒身形成帽簷）
    dome = lathe([(0, -D / 2 - 0.02), (R_top + 0.015, -D / 2 - 0.02), (R_top + 0.015, D / 2 + 0.02), (0, D / 2 + 0.02)], 32, a0=0, a1=math.pi)
    dome.transform(Rx(-math.pi / 2))  # 原 Y 軸 → Z 軸；半圓朝 +Y
    # 經過 Rx(-90°)：(x, y, z)->(x, z, -y)；原 a∈[0,π] 的 z=r sin a ≥0 → 新 y = r sin a ≥0
    parts.append(Node(f'{name}_DomeTop', '圓弧頂蓋', dome, paint, t=(0, top_y, 0)))
    # 雙投信口（前面上方）
    for k, sx in enumerate((-0.12, 0.12)):
        parts.append(Node(f'{name}_Slot_{"L" if k == 0 else "R"}', '投信口', box(0.17, 0.045, 0.03, 0, 0, 0), 'dark_slot',
                          t=(sx, top_y - 0.10, D / 2 + 0.005)))
        parts.append(Node(f'{name}_SlotHood_{"L" if k == 0 else "R"}', '投信口遮簷', box(0.19, 0.015, 0.05, 0, 0, 0), paint,
                          t=(sx, top_y - 0.07, D / 2 + 0.02)))
    # 取信門（前面板）＋鎖
    parts.append(Node(f'{name}_Door', '取信門', box(0.40, 0.36, 0.015, 0, 0, 0), paint, t=(0, ped_h + 0.26, D / 2 + 0.008)))
    parts.append(Node(f'{name}_Lock', '門鎖', cylinder(0.018, 0.02, 16).transform(Rx(math.pi / 2)), 'chrome', t=(0.15, ped_h + 0.36, D / 2 + 0.016)))
    # 「郵」字貼花（門上方）
    parts.append(Node(f'{name}_Label_Yu', '「郵」字', quad_decal(0.22, 0.22), 'yu_label', t=(0, ped_h + 0.27, D / 2 + 0.0165)))
    return Node(name, zh, children=parts, t=(x, 0.15, z))


# ---------------- 速克達（長約 1.80 m）
def scooter(x, z):
    parts = []
    WR = 0.23
    for nm, zh, px in (('Scooter_RearWheel', '後輪', -0.66), ('Scooter_FrontWheel', '前輪', 0.64)):
        tire = torus(0.17, 0.06, 48, 14).transform(Rx(math.pi / 2))
        rim = cylinder(0.13, 0.09, 32).transform(T(0, -0.045, 0)).transform(Rx(math.pi / 2))
        hub = cylinder(0.04, 0.13, 16).transform(T(0, -0.065, 0)).transform(Rx(math.pi / 2))
        wheel = Node(nm, zh, children=[
            Node(nm + '_Tire', '輪胎', tire, 'rubber'),
            Node(nm + '_Rim', '輪框', rim, 'steel'),
            Node(nm + '_Hub', '輪轂', hub, 'chrome')], t=(px, WR, 0))
        parts.append(wheel)
    # 後車殼（側面輪廓擠出）
    rear_profile = [(-0.92, 0.50), (-0.88, 0.62), (-0.70, 0.70), (-0.20, 0.70), (-0.08, 0.60), (-0.05, 0.42),
                    (-0.30, 0.36), (-0.52, 0.44), (-0.80, 0.42)]
    parts.append(Node('Scooter_RearBody', '後車殼', extrude(rear_profile, 0.34), 'scooter_paint'))
    parts.append(Node('Scooter_SideStripe', '車身飾條', extrude([(-0.85, 0.56), (-0.25, 0.60), (-0.12, 0.55), (-0.82, 0.52)], 0.345), 'scooter_accent'))
    # 引擎搖臂
    parts.append(Node('Scooter_EngineSwingarm', '引擎搖臂', box(0.50, 0.16, 0.16, -0.42, 0.30, 0.06), 'dark_steel'))
    # 腳踏板
    parts.append(Node('Scooter_Floorboard', '腳踏板', box(0.48, 0.06, 0.32, 0.18, 0.30, 0), 'scooter_paint'))
    parts.append(Node('Scooter_FloorMat', '腳踏墊', box(0.44, 0.01, 0.28, 0.18, 0.335, 0), 'rubber'))
    # 前擋板（腿部護板）
    apron = [(0.40, 0.28), (0.52, 0.30), (0.60, 0.60), (0.62, 0.98), (0.52, 1.00), (0.48, 0.70), (0.42, 0.40)]
    parts.append(Node('Scooter_FrontApron', '前擋板', extrude(apron, 0.40), 'scooter_paint'))
    # 座墊
    seat = [(-0.78, 0.70), (-0.76, 0.76), (-0.60, 0.80), (-0.25, 0.79), (-0.12, 0.76), (-0.12, 0.70)]
    parts.append(Node('Scooter_Seat', '座墊', extrude(seat, 0.30), 'seat_leather'))
    # 前叉＋龍頭柱
    fork = Geo()
    for sz in (-0.07, 0.07):
        fork.merge(cylinder(0.018, 0.62, 12).transform(Rz(math.radians(22))).transform(T(0.64, WR, sz)))
    parts.append(Node('Scooter_FrontFork', '前叉', fork, 'chrome'))
    parts.append(Node('Scooter_SteeringColumn', '龍頭柱', cylinder(0.03, 0.40, 16).transform(Rz(math.radians(22))).transform(T(0.47, 0.80, 0)), 'dark_steel'))
    # 把手（橫桿＋握把＋車頭罩）
    bar = Geo().merge(cylinder(0.014, 0.66, 16).transform(T(0, -0.33, 0)).transform(Rx(math.pi / 2)))
    grips = Geo()
    for sz in (-0.30, 0.30):
        grips.merge(cylinder(0.019, 0.11, 16).transform(T(0, -0.055, 0)).transform(Rx(math.pi / 2)).transform(T(0, 0, sz)))
    parts.append(Node('Scooter_Handlebar', '把手', children=[
        Node('Scooter_Handlebar_Bar', '把手橫桿', bar, 'chrome'),
        Node('Scooter_Handlebar_Grips', '握把', grips, 'rubber'),
        Node('Scooter_HandlebarCover', '車頭罩', extrude([(-0.10, -0.03), (0.12, -0.04), (0.16, 0.04), (0.02, 0.09), (-0.10, 0.05)], 0.30), 'scooter_paint'),
    ], t=(0.36, 1.02, 0)))
    # 頭燈
    hl = sphere(0.065, 20, 12, sy=0.8).transform(S(0.6, 1, 1.4))
    parts.append(Node('Scooter_Headlight', '頭燈', hl, 'headlight', t=(0.53, 1.03, 0)))
    # 後照鏡
    for side, sz in (('L', -0.24), ('R', 0.24)):
        stalk = cylinder(0.007, 0.16, 8).transform(Rz(math.radians(-10)))
        glass = sphere(0.055, 16, 10).transform(S(0.35, 0.7, 1.0)).transform(T(0.03, 0.17, 0))
        parts.append(Node(f'Scooter_Mirror_{side}', f'後照鏡（{"左" if side == "L" else "右"}）', children=[
            Node(f'Scooter_Mirror_{side}_Stalk', '鏡桿', stalk, 'chrome'),
            Node(f'Scooter_Mirror_{side}_Glass', '鏡面', glass, 'mirror_glass')], t=(0.36, 1.04, sz)))
    # 前土除
    fender = lathe([(0.20, -0.06), (0.24, -0.06), (0.24, 0.06), (0.20, 0.06)], 24, a0=math.radians(20), a1=math.radians(150))
    fender.transform(Rx(-math.pi / 2))
    parts.append(Node('Scooter_FrontFender', '前土除', fender, 'scooter_paint', t=(0.64, WR, 0)))
    # 尾燈、車牌（空白）、排氣管、側柱
    parts.append(Node('Scooter_TailLight', '尾燈', box(0.04, 0.06, 0.20, 0, 0, 0), 'taillight', t=(-0.91, 0.58, 0)))
    parts.append(Node('Scooter_LicensePlate', '車牌（空白）', box(0.01, 0.12, 0.21, 0, 0, 0), 'plate_white', t=(-0.93, 0.42, 0)))
    exhaust = cylinder(0.045, 0.42, 20).transform(Rz(math.radians(80)))
    parts.append(Node('Scooter_Exhaust', '排氣管', exhaust, 'chrome', t=(-0.30, 0.26, -0.16)))
    stand = cylinder(0.012, 0.30, 8).transform(Rz(math.radians(-28)))
    parts.append(Node('Scooter_Kickstand', '側柱', stand, 'dark_steel', t=(-0.02, 0.006, -0.14)))
    return Node('Scooter', '速克達機車', children=parts, t=(x, 0.15, z))


# ---------------- 路燈（高約 7.5 m）
def street_lamp(x, z):
    parts = []
    parts.append(Node('StreetLamp_Base', '燈座', lathe([(0, 0), (0.20, 0), (0.20, 0.08), (0.15, 0.12), (0.13, 0.55), (0.10, 0.62), (0, 0.62)], 32), 'lamp_pole'))
    parts.append(Node('StreetLamp_Pole', '燈桿', cylinder(0.085, 6.6, 24, r2=0.06, caps=True), 'lamp_pole', t=(0, 0.6, 0)))
    # 彎臂：自燈桿 y=6.7 處沿半徑 0.6 m 圓弧彎出，再水平伸出至 z=1.4
    arm = Geo()
    Rarc, n = 0.6, 10
    pts = [(Rarc + Rarc * math.cos(math.pi - math.pi / 2 * k / n), 6.7 + Rarc * math.sin(math.pi - math.pi / 2 * k / n)) for k in range(n + 1)]
    pts += [(1.0, 7.3), (1.4, 7.3)]
    for (z0, y0), (z1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(z1 - z0, y1 - y0)
        ang = math.atan2(z1 - z0, y1 - y0)
        arm.merge(cylinder(0.045, L + 0.01, 16, caps=False).transform(Rx(ang)).transform(T(0, y0, z0)))
    parts.append(Node('StreetLamp_Arm', '燈臂', arm, 'lamp_pole'))
    endz = pts[-1][0]
    head = lathe([(0, 0.10), (0.16, 0.08), (0.30, 0.0), (0.30, -0.03), (0, -0.03)], 32).transform(S(1.0, 1.0, 1.6))
    parts.append(Node('StreetLamp_Head', '燈頭', head, 'lamp_pole', t=(0, 7.30, endz + 0.10)))
    glass = lathe([(0, -0.03), (0.26, -0.03), (0.22, -0.08), (0, -0.09)], 32).transform(S(1.0, 1.0, 1.6))
    parts.append(Node('StreetLamp_Light', '燈罩（發光）', glass, 'lamp_glass', t=(0, 7.30, endz + 0.10)))
    return Node('StreetLamp', '路燈', children=parts, t=(x, 0.15, z))


# ---------------- 人行道（8 m × 3 m）
def sidewalk():
    parts = []
    L, Wd, H = 8.0, 3.0, 0.15
    parts.append(Node('Sidewalk_Slab', '人行道基座', box(L, H - 0.02, Wd, 0, (H - 0.02) / 2, 0), 'concrete'))
    ta, tb = Geo(), Geo()
    ts = 0.5
    for i in range(int(L / ts)):
        for j in range(int((Wd - 0.2) / ts) + 1):
            zc = -Wd / 2 + ts / 2 + j * ts
            if zc + ts / 2 > Wd / 2 - 0.2 + 1e-6:
                continue
            g = box(ts - 0.012, 0.02, ts - 0.012, -L / 2 + ts / 2 + i * ts, H - 0.01, zc)
            (ta if (i + j) % 2 == 0 else tb).merge(g)
    parts.append(Node('Sidewalk_Tiles_A', '紅磚（深）', ta, 'tile_a'))
    parts.append(Node('Sidewalk_Tiles_B', '紅磚（淺）', tb, 'tile_b'))
    parts.append(Node('Sidewalk_Curb', '路緣石', box(L, 0.18, 0.2, 0, 0.09, Wd / 2 - 0.1), 'curb_paint'))
    parts.append(Node('Road_Asphalt', '柏油路面', box(L, 0.02, 2.5, 0, 0.01, Wd / 2 + 1.25), 'asphalt'))
    parts.append(Node('Road_YellowLine', '路邊黃線', box(L, 0.005, 0.1, 0, 0.0225, Wd / 2 + 0.15), 'road_line'))
    return Node('Sidewalk', '人行道', children=parts)


# ======================================================== glTF 輸出
def build_scene():
    return Node('StreetCorner', '台灣街角', children=[
        sidewalk(),
        mailbox('Mailbox_Green', '綠色郵筒', 'green_paint', -2.6, -0.7),
        mailbox('Mailbox_Red', '紅色郵筒', 'red_paint', -1.9, -0.7),
        scooter(0.6, 0.55),
        street_lamp(3.2, 1.0),
    ])


def write_glb(root, path):
    gl = {"asset": {"version": "2.0", "generator": "build_glb.py（自製 Python glTF 輸出器）"},
          "scene": 0, "scenes": [{"name": "台灣街角", "nodes": [0]}],
          "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": []}
    blob = bytearray()

    def add_view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob); blob.extend(data)
        bv = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            bv["target"] = target
        gl["bufferViews"].append(bv)
        return len(gl["bufferViews"]) - 1

    def add_acc(arr, ctype, typ, target, mm=False):
        bv = add_view(arr.tobytes(), target)
        acc = {"bufferView": bv, "componentType": ctype, "count": int(arr.shape[0]), "type": typ}
        if mm:
            acc["min"] = arr.min(0).astype(float).tolist(); acc["max"] = arr.max(0).astype(float).tolist()
        gl["accessors"].append(acc)
        return len(gl["accessors"]) - 1

    mat_index = {}
    yu_png = make_yu_texture()
    img_bv = add_view(yu_png)
    gl["images"] = [{"bufferView": img_bv, "mimeType": "image/png", "name": "郵字貼圖"}]
    gl["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}]
    gl["textures"] = [{"sampler": 0, "source": 0}]
    for k, m in MATS.items():
        pm = {"baseColorFactor": [round(v, 5) for v in m['color']], "metallicFactor": m['metallic'], "roughnessFactor": m['rough']}
        if m['tex']:
            pm["baseColorTexture"] = {"index": 0}
        md = {"name": k, "pbrMetallicRoughness": pm}
        if m['emissive']:
            md["emissiveFactor"] = m['emissive']
        if m['alpha_mask']:
            md["alphaMode"] = "MASK"; md["alphaCutoff"] = 0.5
        if m['double']:
            md["doubleSided"] = True
        mat_index[k] = len(gl["materials"]); gl["materials"].append(md)

    tri_total = 0

    def emit(node):
        nonlocal tri_total
        idx = len(gl["nodes"])
        nd = {"name": node.name, "extras": {"name_zh": node.zh}}
        gl["nodes"].append(nd)
        if any(abs(v) > 1e-12 for v in node.t):
            nd["translation"] = [round(float(v), 6) for v in node.t]
        if node.geo is not None:
            g = node.geo
            P = np.asarray(g.p, np.float32); N = np.asarray(g.n, np.float32); UV = np.asarray(g.uv, np.float32)
            I = np.asarray(g.i, np.uint32)
            tri_total += len(I) // 3
            prim = {"attributes": {"POSITION": add_acc(P, 5126, "VEC3", 34962, mm=True),
                                   "NORMAL": add_acc(N, 5126, "VEC3", 34962)},
                    "indices": add_acc(I.reshape(-1, 1) if False else I, 5125, "SCALAR", 34963),
                    "material": mat_index[node.mat], "mode": 4}
            if MATS[node.mat]['tex']:
                prim["attributes"]["TEXCOORD_0"] = add_acc(UV, 5126, "VEC2", 34962)
            gl["meshes"].append({"name": node.name + "_mesh", "primitives": [prim]})
            nd["mesh"] = len(gl["meshes"]) - 1
        if node.children:
            nd["children"] = [emit(c) for c in node.children]
        return idx

    emit(root)
    # 修正 indices accessor 的 count（SCALAR）
    for acc in gl["accessors"]:
        pass
    gl["buffers"] = [{"byteLength": len(blob)}]
    js = json.dumps(gl, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    while len(js) % 4:
        js += b' '
    while len(blob) % 4:
        blob.append(0)
    total = 12 + 8 + len(js) + 8 + len(blob)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(blob)
    return gl, tri_total


def world_bounds(root):
    """回傳每個頂層物件（與其主要零件）的世界座標 AABB。"""
    out = {}

    def walk(n, M, acc):
        M2 = M @ T(*n.t)
        if n.geo is not None:
            P = np.c_[np.asarray(n.geo.p), np.ones(len(n.geo.p))] @ M2.T
            acc.append(P[:, :3])
        for c in n.children:
            walk(c, M2, acc)

    for top in root.children:
        acc = []
        walk(top, T(*root.t), acc)
        A = np.vstack(acc)
        mn, mx = A.min(0), A.max(0)
        out[top.name] = {"name_zh": top.zh, "min": [round(v, 4) for v in mn], "max": [round(v, 4) for v in mx],
                         "size_m": {"x": round(mx[0] - mn[0], 3), "y_height": round(mx[1] - mn[1], 3), "z": round(mx[2] - mn[2], 3)}}
    acc = []
    walk(root, np.eye(4), acc)
    A = np.vstack(acc)
    out["_scene"] = {"min": [round(v, 4) for v in A.min(0)], "max": [round(v, 4) for v in A.max(0)]}
    return out


if __name__ == '__main__':
    root = build_scene()
    gl, tris = write_glb(root, os.path.join(HERE, 'street_corner.glb'))
    bounds = world_bounds(root)
    info = {"nodes": len(gl["nodes"]), "meshes": len(gl["meshes"]), "materials": len(gl["materials"]), "triangles": tris,
            "bounds": bounds, "file_bytes": os.path.getsize(os.path.join(HERE, 'street_corner.glb'))}
    with open(os.path.join(HERE, '_build_info.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: info[k] for k in ("nodes", "meshes", "materials", "triangles", "file_bytes")}, ensure_ascii=False))
    for k, v in bounds.items():
        print(k, v.get("size_m"), v["min"], v["max"])
