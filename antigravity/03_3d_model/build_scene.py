import io
import json
import math
import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
GLB_PATH = OUT_DIR / "street_corner.glb"


# ---------- Procedural Geometry Primitives (Y-up, meters) ----------
def transform_pts(verts, mat4):
    v = np.asarray(verts, dtype=np.float32)
    ones = np.ones((len(v), 1), dtype=np.float32)
    vh = np.hstack([v, ones]) @ mat4.T
    return vh[:, :3]


def mat_trs(t=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0, s=(1, 1, 1)):
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0, 0], [0, cx, -sx, 0], [0, sx, cx, 0], [0, 0, 0, 1]], dtype=np.float32)
    Ry = np.array([[cy, 0, sy, 0], [0, 1, 0, 0], [-sy, 0, cy, 0], [0, 0, 0, 1]], dtype=np.float32)
    Rz = np.array([[cz, -sz, 0, 0], [sz, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=np.float32)
    S = np.diag([s[0], s[1], s[2], 1.0]).astype(np.float32)
    T = np.eye(4, dtype=np.float32)
    T[:3, 3] = t
    return T @ Rz @ Ry @ Rx @ S


def compute_normals(positions, indices):
    pos = np.asarray(positions, dtype=np.float32)
    idx = np.asarray(indices, dtype=np.uint32).reshape(-1, 3)
    nrm = np.zeros_like(pos)
    v0 = pos[idx[:, 0]]
    v1 = pos[idx[:, 1]]
    v2 = pos[idx[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    for k in range(3):
        np.add.at(nrm, idx[:, k], fn)
    lens = np.linalg.norm(nrm, axis=1, keepdims=True)
    lens[lens < 1e-8] = 1.0
    return nrm / lens


def make_box(wx, hy, dz, cx=0.0, cy=0.0, cz=0.0, uv_scale=(1.0, 1.0)):
    hx, hh, hz = wx * 0.5, hy * 0.5, dz * 0.5
    faces = [
        # +Z
        ([(-hx, -hh, hz), (hx, -hh, hz), (hx, hh, hz), (-hx, hh, hz)], (0, 0, 1), (wx * uv_scale[0], hy * uv_scale[1])),
        # -Z
        ([(hx, -hh, -hz), (-hx, -hh, -hz), (-hx, hh, -hz), (hx, hh, -hz)], (0, 0, -1), (wx * uv_scale[0], hy * uv_scale[1])),
        # +X
        ([(hx, -hh, hz), (hx, -hh, -hz), (hx, hh, -hz), (hx, hh, hz)], (1, 0, 0), (dz * uv_scale[0], hy * uv_scale[1])),
        # -X
        ([(-hx, -hh, -hz), (-hx, -hh, hz), (-hx, hh, hz), (-hx, hh, -hz)], (-1, 0, 0), (dz * uv_scale[0], hy * uv_scale[1])),
        # +Y
        ([(-hx, hh, hz), (hx, hh, hz), (hx, hh, -hz), (-hx, hh, -hz)], (0, 1, 0), (wx * uv_scale[0], dz * uv_scale[1])),
        # -Y
        ([(-hx, -hh, -hz), (hx, -hh, -hz), (hx, -hh, hz), (-hx, -hh, hz)], (0, -1, 0), (wx * uv_scale[0], dz * uv_scale[1])),
    ]
    pos, nrm, uvs, idx = [], [], [], []
    for verts, normal, (us, vs) in faces:
        base = len(pos)
        for v in verts:
            pos.append((v[0] + cx, v[1] + cy, v[2] + cz))
            nrm.append(normal)
        uvs.extend([(0, vs), (us, vs), (us, 0), (0, 0)])
        idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return np.array(pos, np.float32), np.array(nrm, np.float32), np.array(uvs, np.float32), np.array(idx, np.uint32)


def make_cylinder(r_bot, r_top, height, segs=24, cy=0.0, capped=True):
    hh = height * 0.5
    pos, nrm, uvs, idx = [], [], [], []
    # Side
    for i in range(segs + 1):
        u = i / segs
        ang = u * 2.0 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        slope = (r_bot - r_top) / max(height, 1e-5)
        nx, nz = ca, sa
        ny = slope
        nl = math.sqrt(nx * nx + ny * ny + nz * nz)
        pos.append((r_bot * ca, cy - hh, r_bot * sa))
        nrm.append((nx / nl, ny / nl, nz / nl))
        uvs.append((u, 0.0))
        pos.append((r_top * ca, cy + hh, r_top * sa))
        nrm.append((nx / nl, ny / nl, nz / nl))
        uvs.append((u, 1.0))
    for i in range(segs):
        a = i * 2
        b = a + 1
        c = a + 2
        d = a + 3
        idx.extend([a, c, b, b, c, d])
    if capped:
        if r_top > 1e-5:
            tc = len(pos)
            pos.append((0.0, cy + hh, 0.0)); nrm.append((0.0, 1.0, 0.0)); uvs.append((0.5, 0.5))
            for i in range(segs + 1):
                ang = (i / segs) * 2.0 * math.pi
                pos.append((r_top * math.cos(ang), cy + hh, r_top * math.sin(ang)))
                nrm.append((0.0, 1.0, 0.0))
                uvs.append((0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang)))
            for i in range(segs):
                idx.extend([tc, tc + 1 + i + 1, tc + 1 + i])
        if r_bot > 1e-5:
            bc = len(pos)
            pos.append((0.0, cy - hh, 0.0)); nrm.append((0.0, -1.0, 0.0)); uvs.append((0.5, 0.5))
            for i in range(segs + 1):
                ang = (i / segs) * 2.0 * math.pi
                pos.append((r_bot * math.cos(ang), cy - hh, r_bot * math.sin(ang)))
                nrm.append((0.0, -1.0, 0.0))
                uvs.append((0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang)))
            for i in range(segs):
                idx.extend([bc, bc + 1 + i, bc + 1 + i + 1])
    return np.array(pos, np.float32), np.array(nrm, np.float32), np.array(uvs, np.float32), np.array(idx, np.uint32)


def make_torus(major_r, minor_r, maj_segs=28, min_segs=14):
    # Torus in XY plane (axis along Z, great for wheels!)
    pos, nrm, uvs, idx = [], [], [], []
    for i in range(maj_segs + 1):
        u = i / maj_segs
        theta = u * 2.0 * math.pi
        ct, st = math.cos(theta), math.sin(theta)
        for j in range(min_segs + 1):
            v = j / min_segs
            phi = v * 2.0 * math.pi
            cp, sp = math.cos(phi), math.sin(phi)
            x = (major_r + minor_r * cp) * ct
            y = (major_r + minor_r * cp) * st
            z = minor_r * sp
            nx = cp * ct
            ny = cp * st
            nz = sp
            pos.append((x, y, z)); nrm.append((nx, ny, nz)); uvs.append((u, v))
    stride = min_segs + 1
    for i in range(maj_segs):
        for j in range(min_segs):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            idx.extend([a, b, c, a, c, d])
    return np.array(pos, np.float32), np.array(nrm, np.float32), np.array(uvs, np.float32), np.array(idx, np.uint32)


def make_sphere_dome(radius, lat_segs=10, lon_segs=24, half_top=True):
    pos, nrm, uvs, idx = [], [], [], []
    max_lat = lat_segs // 2 if half_top else lat_segs
    for i in range(max_lat + 1):
        v = i / lat_segs
        phi = v * math.pi  # 0 at top (+Y), pi at bottom (-Y)
        sp, cp = math.sin(phi), math.cos(phi)
        for j in range(lon_segs + 1):
            u = j / lon_segs
            theta = u * 2.0 * math.pi
            st, ct = math.sin(theta), math.cos(theta)
            nx, ny, nz = sp * ct, cp, sp * st
            pos.append((radius * nx, radius * ny, radius * nz))
            nrm.append((nx, ny, nz))
            uvs.append((u, v))
    stride = lon_segs + 1
    for i in range(max_lat):
        for j in range(lon_segs):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            idx.extend([a, c, b, a, d, c])
    return np.array(pos, np.float32), np.array(nrm, np.float32), np.array(uvs, np.float32), np.array(idx, np.uint32)


def make_tube_along_points(pts, radius, segs=12):
    pts = [np.array(p, dtype=np.float32) for p in pts]
    pos, nrm, uvs, idx = [], [], [], []
    prev_up = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    for k, p in enumerate(pts):
        if k == 0:
            t = pts[1] - pts[0]
        elif k == len(pts) - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[k + 1] - pts[k - 1]
        t = t / max(np.linalg.norm(t), 1e-6)
        if abs(np.dot(t, prev_up)) > 0.92:
            prev_up = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        b = np.cross(t, prev_up); b /= max(np.linalg.norm(b), 1e-6)
        n = np.cross(b, t); n /= max(np.linalg.norm(n), 1e-6)
        prev_up = n
        for j in range(segs + 1):
            ang = (j / segs) * 2.0 * math.pi
            d = math.cos(ang) * n + math.sin(ang) * b
            pos.append(tuple((p + radius * d).tolist()))
            nrm.append(tuple(d.tolist()))
            uvs.append((j / segs, k / max(1, len(pts) - 1)))
    stride = segs + 1
    for k in range(len(pts) - 1):
        for j in range(segs):
            a = k * stride + j
            b = (k + 1) * stride + j
            c = (k + 1) * stride + (j + 1)
            d = k * stride + (j + 1)
            idx.extend([a, c, b, a, d, c])
    return np.array(pos, np.float32), np.array(nrm, np.float32), np.array(uvs, np.float32), np.array(idx, np.uint32)


def merge_geoms(geom_list):
    pos_all, nrm_all, uv_all, idx_all = [], [], [], []
    offset = 0
    for p, n, u, ix in geom_list:
        pos_all.append(p)
        nrm_all.append(n)
        uv_all.append(u)
        idx_all.append(ix + offset)
        offset += len(p)
    return (
        np.vstack(pos_all).astype(np.float32),
        np.vstack(nrm_all).astype(np.float32),
        np.vstack(uv_all).astype(np.float32),
        np.concatenate(idx_all).astype(np.uint32),
    )


def xform_geom(geom, mat4):
    p, n, u, ix = geom
    p2 = transform_pts(p, mat4)
    rot = mat4[:3, :3]
    n2 = (n @ np.linalg.inv(rot))
    lens = np.linalg.norm(n2, axis=1, keepdims=True)
    lens[lens < 1e-8] = 1.0
    n2 = (n2 / lens).astype(np.float32)
    return p2, n2, u, ix


# ---------- Procedural Textures ----------
def make_postbox_tex(bg_rgb, text_rgb=(255, 255, 255)):
    img = Image.new("RGBA", (256, 256), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 245, 245], outline=(255, 255, 255, 210), width=6)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\kaiu.ttf", 145)
    except Exception:
        font = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 145)
    bbox = draw.textbbox((0, 0), "郵", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((256 - tw) / 2 - bbox[0], (256 - th) / 2 - bbox[1]), "郵", fill=text_rgb + (255,), font=font)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def make_sidewalk_tex():
    img = Image.new("RGBA", (256, 256), (196, 134, 114, 255))
    draw = ImageDraw.Draw(img)
    # Red-brick sidewalk tile pattern
    for r in range(4):
        for c in range(4):
            x0, y0 = c * 64, r * 64
            shade = ((r * 7 + c * 13) % 14) - 7
            col = (192 + shade, 126 + shade, 108 + shade, 255)
            draw.rectangle([x0 + 2, y0 + 2, x0 + 61, y0 + 61], fill=col)
            draw.rectangle([x0 + 6, y0 + 6, x0 + 57, y0 + 57], outline=(165, 104, 88, 255), width=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def make_asphalt_tex():
    rng = np.random.default_rng(42)
    base = np.full((256, 256, 3), 58, dtype=np.int16)
    noise = rng.integers(-12, 13, size=(256, 256, 1))
    arr = np.clip(base + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").convert("RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ---------- glTF 2.0 GLB Builder ----------
class GLBBuilder:
    def __init__(self):
        self.bin = bytearray()
        self.buffer_views = []
        self.accessors = []
        self.images = []
        self.samplers = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
        self.textures = []
        self.materials = []
        self.meshes = []
        self.nodes = []
        self.root_children = []
        self.stats_nodes = []

    def _append_bin(self, data: bytes, target=None):
        while len(self.bin) % 4 != 0:
            self.bin.append(0)
        offset = len(self.bin)
        self.bin.extend(data)
        bv = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target is not None:
            bv["target"] = target
        idx = len(self.buffer_views)
        self.buffer_views.append(bv)
        return idx

    def add_texture(self, png_bytes: bytes):
        bv_idx = self._append_bin(png_bytes)
        img_idx = len(self.images)
        self.images.append({"bufferView": bv_idx, "mimeType": "image/png"})
        tex_idx = len(self.textures)
        self.textures.append({"sampler": 0, "source": img_idx})
        return tex_idx

    def add_material(self, name, base_color=(0.8, 0.8, 0.8, 1.0), metallic=0.1, roughness=0.6,
                     tex_idx=None, emissive=(0.0, 0.0, 0.0), double_sided=False):
        pbr = {
            "baseColorFactor": [float(c) for c in base_color],
            "metallicFactor": float(metallic),
            "roughnessFactor": float(roughness),
        }
        if tex_idx is not None:
            pbr["baseColorTexture"] = {"index": tex_idx}
        mat = {"name": name, "pbrMetallicRoughness": pbr}
        if any(e > 0 for e in emissive):
            mat["emissiveFactor"] = [float(e) for e in emissive]
        if double_sided:
            mat["doubleSided"] = True
        idx = len(self.materials)
        self.materials.append(mat)
        return idx

    def _add_accessor(self, bv_idx, comp_type, count, acc_type, min_v=None, max_v=None):
        acc = {
            "bufferView": bv_idx,
            "componentType": comp_type,
            "count": int(count),
            "type": acc_type,
        }
        if min_v is not None:
            acc["min"] = [float(x) for x in min_v]
            acc["max"] = [float(x) for x in max_v]
        idx = len(self.accessors)
        self.accessors.append(acc)
        return idx

    def add_mesh_node(self, name, primitives_spec, translation=(0, 0, 0), rotation_euler=None, parent_idx=None):
        # primitives_spec: list of (geom_tuple, material_idx)
        prims = []
        tri_count = 0
        for (pos, nrm, uv, idx), mat_idx in primitives_spec:
            pos = np.ascontiguousarray(pos, dtype=np.float32)
            nrm = np.ascontiguousarray(nrm, dtype=np.float32)
            uv = np.ascontiguousarray(uv, dtype=np.float32)
            idx = np.ascontiguousarray(idx, dtype=np.uint32)

            bv_pos = self._append_bin(pos.tobytes(), 34962)
            bv_nrm = self._append_bin(nrm.tobytes(), 34962)
            bv_uv = self._append_bin(uv.tobytes(), 34962)
            bv_idx = self._append_bin(idx.tobytes(), 34963)

            acc_pos = self._add_accessor(bv_pos, 5126, len(pos), "VEC3", pos.min(axis=0), pos.max(axis=0))
            acc_nrm = self._add_accessor(bv_nrm, 5126, len(nrm), "VEC3")
            acc_uv = self._add_accessor(bv_uv, 5126, len(uv), "VEC2")
            acc_idx = self._add_accessor(bv_idx, 5125, len(idx), "SCALAR")

            prims.append({
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm, "TEXCOORD_0": acc_uv},
                "indices": acc_idx,
                "material": mat_idx,
            })
            tri_count += len(idx) // 3

        mesh_idx = len(self.meshes)
        self.meshes.append({"name": name, "primitives": prims})
        node = {"name": name, "mesh": mesh_idx}
        if any(abs(v) > 1e-6 for v in translation):
            node["translation"] = [float(v) for v in translation]
        if rotation_euler:
            # Convert ZYX Euler to quaternion
            rx, ry, rz = rotation_euler
            cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
            cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
            cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
            qw = cx * cy * cz + sx * sy * sz
            qx = sx * cy * cz - cx * sy * sz
            qy = cx * sy * cz + sx * cy * sz
            qz = cx * cy * sz - sx * sy * cz
            node["rotation"] = [float(qx), float(qy), float(qz), float(qw)]

        node_idx = len(self.nodes)
        self.nodes.append(node)
        if parent_idx is None:
            self.root_children.append(node_idx)
        else:
            self.nodes[parent_idx].setdefault("children", []).append(node_idx)
        self.stats_nodes.append({"name": name, "triangles": int(tri_count)})
        return node_idx

    def add_group_node(self, name, translation=(0, 0, 0), rotation_euler=None, parent_idx=None):
        node = {"name": name, "children": []}
        if any(abs(v) > 1e-6 for v in translation):
            node["translation"] = [float(v) for v in translation]
        if rotation_euler:
            rx, ry, rz = rotation_euler
            cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
            cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
            cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
            node["rotation"] = [
                float(sx * cy * cz - cx * sy * sz),
                float(cx * sy * cz + sx * cy * sz),
                float(cx * cy * sz - sx * sy * cz),
                float(cx * cy * cz + sx * sy * sz),
            ]
        node_idx = len(self.nodes)
        self.nodes.append(node)
        if parent_idx is None:
            self.root_children.append(node_idx)
        else:
            self.nodes[parent_idx].setdefault("children", []).append(node_idx)
        self.stats_nodes.append({"name": name, "triangles": 0})
        return node_idx

    def save_glb(self, out_path: Path):
        while len(self.bin) % 4 != 0:
            self.bin.append(0)
        gltf = {
            "asset": {"version": "2.0", "generator": "Antigravity Procedural StreetCorner Builder"},
            "scene": 0,
            "scenes": [{"name": "TaiwanStreetCorner", "nodes": self.root_children}],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "materials": self.materials,
            "textures": self.textures,
            "images": self.images,
            "samplers": self.samplers,
            "accessors": self.accessors,
            "bufferViews": self.buffer_views,
            "buffers": [{"byteLength": len(self.bin)}],
        }
        json_bytes = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        while len(json_bytes) % 4 != 0:
            json_bytes += b" "

        total_len = 12 + 8 + len(json_bytes) + 8 + len(self.bin)
        header = struct.pack("<III", 0x46546C67, 2, total_len)
        json_hdr = struct.pack("<II", len(json_bytes), 0x4E4F534A)
        bin_hdr = struct.pack("<II", len(self.bin), 0x004E4942)
        out_path.write_bytes(header + json_hdr + json_bytes + bin_hdr + self.bin)


def build_postbox(builder, prefix, x, z, body_mat, dark_mat, plaque_mat, base_y=0.15):
    grp = builder.add_group_node(f"{prefix}_Group", translation=(x, base_y, z))
    # Pedestal: 0.00 .. 0.16m
    builder.add_mesh_node(f"{prefix}_Pedestal", [(make_box(0.36, 0.16, 0.34, cy=0.08), dark_mat)], parent_idx=grp)
    # Main body: 0.16 .. 0.96m (h=0.80m)
    builder.add_mesh_node(f"{prefix}_Body", [(make_box(0.32, 0.80, 0.30, cy=0.56), body_mat)], parent_idx=grp)
    # Curved dome hood: 0.96 .. 1.20m (total height = 1.20m!)
    dome = xform_geom(make_sphere_dome(0.165, 10, 22, half_top=True), mat_trs(t=(0, 1.035, 0), s=(1.05, 1.0, 1.0)))
    rim = make_box(0.36, 0.08, 0.35, cy=1.00)
    builder.add_mesh_node(f"{prefix}_Hood", [(merge_geoms([dome, rim]), body_mat)], parent_idx=grp)
    # Mail slot visor on +Z face
    slot_hood = make_box(0.22, 0.05, 0.05, cy=0.88, cz=0.165)
    slot_gap = make_box(0.19, 0.025, 0.02, cy=0.85, cz=0.155)
    builder.add_mesh_node(f"{prefix}_Slot", [(slot_hood, body_mat), (slot_gap, dark_mat)], parent_idx=grp)
    # Front "郵" plaque facing +Z
    plaque = make_box(0.20, 0.20, 0.015, cy=0.66, cz=0.152, uv_scale=(5.0, 5.0))
    builder.add_mesh_node(f"{prefix}_Plaque", [(plaque, plaque_mat)], parent_idx=grp)


def build_scooter(builder, x, z, ry, mats):
    grp = builder.add_group_node("Scooter_Root", translation=(x, 0.0, z), rotation_euler=(0, ry, 0))
    r_wheel = 0.21

    def make_wheel(node_name, wx):
        tire = make_torus(0.155, 0.055, 28, 14)
        rim_hub = xform_geom(make_cylinder(0.105, 0.105, 0.06, 20), mat_trs(rx=math.pi / 2))
        spokes = [rim_hub]
        for k in range(5):
            ang = k * 2 * math.pi / 5
            sp = xform_geom(make_box(0.022, 0.21, 0.03), mat_trs(rz=ang))
            spokes.append(sp)
        disc = xform_geom(make_cylinder(0.085, 0.085, 0.012, 20), mat_trs(t=(0, 0, 0.042), rx=math.pi / 2))
        builder.add_mesh_node(
            node_name,
            [(tire, mats["rubber"]), (merge_geoms(spokes), mats["alloy"]), (disc, mats["chrome"])],
            translation=(wx, r_wheel, 0.0),
            parent_idx=grp,
        )

    # Front (+X) & Rear (-X) wheels touching y=0
    make_wheel("Scooter_FrontWheel", 0.62)
    make_wheel("Scooter_RearWheel", -0.58)

    # Front Fork
    fork_l = xform_geom(make_cylinder(0.022, 0.024, 0.56, 12), mat_trs(t=(0.56, 0.45, 0.06), rz=0.28))
    fork_r = xform_geom(make_cylinder(0.022, 0.024, 0.56, 12), mat_trs(t=(0.56, 0.45, -0.06), rz=0.28))
    fender_f = xform_geom(make_box(0.24, 0.08, 0.14), mat_trs(t=(0.64, 0.44, 0), rz=-0.2))
    builder.add_mesh_node("Scooter_FrontFork", [(merge_geoms([fork_l, fork_r]), mats["chrome"]), (fender_f, mats["scooter_paint"])], parent_idx=grp)

    # Front Shield (Taiwanese step-through scooter front apron)
    shield_main = xform_geom(make_box(0.20, 0.58, 0.38), mat_trs(t=(0.48, 0.65, 0), rz=0.24))
    shield_lower = xform_geom(make_box(0.18, 0.30, 0.34), mat_trs(t=(0.42, 0.38, 0), rz=0.18))
    inner_leg = xform_geom(make_box(0.14, 0.50, 0.32), mat_trs(t=(0.35, 0.56, 0), rz=0.22))
    builder.add_mesh_node(
        "Scooter_FrontShield",
        [(merge_geoms([shield_main, shield_lower]), mats["scooter_paint"]), (inner_leg, mats["dark_plastic"])],
        parent_idx=grp,
    )

    # Flat Floorboard
    floor = make_box(0.56, 0.09, 0.36, cx=0.08, cy=0.26)
    under = make_box(0.54, 0.08, 0.30, cx=0.06, cy=0.19)
    builder.add_mesh_node("Scooter_Floorboard", [(floor, mats["dark_plastic"]), (under, mats["dark_metal"])], parent_idx=grp)

    # Rear Body Side Panels
    rear_main = xform_geom(make_box(0.68, 0.32, 0.40), mat_trs(t=(-0.44, 0.50, 0), rz=-0.06))
    rear_taper = xform_geom(make_box(0.26, 0.24, 0.32), mat_trs(t=(-0.80, 0.53, 0), rz=-0.12))
    mudguard = xform_geom(make_box(0.12, 0.28, 0.18), mat_trs(t=(-0.86, 0.33, 0), rz=0.25))
    builder.add_mesh_node(
        "Scooter_RearBody",
        [(merge_geoms([rear_main, rear_taper]), mats["scooter_paint"]), (mudguard, mats["dark_plastic"])],
        parent_idx=grp,
    )

    # Dual Seat + Rear Grab Rail
    seat_base = xform_geom(make_box(0.68, 0.13, 0.30), mat_trs(t=(-0.38, 0.71, 0), rz=-0.04))
    seat_front = xform_geom(make_box(0.22, 0.11, 0.24), mat_trs(t=(-0.05, 0.69, 0), rz=0.05))
    grab_rail = make_tube_along_points([(-0.62, 0.68, 0.13), (-0.82, 0.72, 0.11), (-0.84, 0.72, 0.0), (-0.82, 0.72, -0.11), (-0.62, 0.68, -0.13)], 0.016, 10)
    builder.add_mesh_node("Scooter_Seat", [(merge_geoms([seat_base, seat_front]), mats["leather"]), (grab_rail, mats["alloy"])], parent_idx=grp)

    # Handlebar & Dashboard Cowl
    cowl = xform_geom(make_box(0.16, 0.15, 0.24), mat_trs(t=(0.38, 1.00, 0), rz=0.18))
    bar = xform_geom(make_cylinder(0.016, 0.016, 0.64, 14), mat_trs(t=(0.35, 0.99, 0), rx=math.pi / 2))
    grip_l = xform_geom(make_cylinder(0.022, 0.022, 0.13, 14), mat_trs(t=(0.35, 0.99, 0.27), rx=math.pi / 2))
    grip_r = xform_geom(make_cylinder(0.022, 0.022, 0.13, 14), mat_trs(t=(0.35, 0.99, -0.27), rx=math.pi / 2))
    builder.add_mesh_node("Scooter_Handlebar", [(cowl, mats["scooter_paint"]), (bar, mats["chrome"]), (merge_geoms([grip_l, grip_r]), mats["rubber"])], parent_idx=grp)

    # Left & Right Mirrors
    for side, zsign in [("Left", 1), ("Right", -1)]:
        stem = make_tube_along_points([(0.36, 1.04, zsign * 0.18), (0.37, 1.15, zsign * 0.23), (0.37, 1.18, zsign * 0.27)], 0.008, 8)
        housing = make_box(0.04, 0.08, 0.13, cx=0.37, cy=1.19, cz=zsign * 0.29)
        builder.add_mesh_node(f"Scooter_Mirror_{side}", [(stem, mats["dark_metal"]), (housing, mats["dark_plastic"])], parent_idx=grp)

    # Headlight & Taillight
    hl = xform_geom(make_cylinder(0.065, 0.065, 0.06, 18), mat_trs(t=(0.56, 0.78, 0), rz=-math.pi / 2 + 0.22))
    tl = make_box(0.05, 0.09, 0.18, cx=-0.92, cy=0.56)
    builder.add_mesh_node("Scooter_Headlight", [(hl, mats["headlight"])], parent_idx=grp)
    builder.add_mesh_node("Scooter_Taillight", [(tl, mats["taillight"])], parent_idx=grp)

    # Exhaust Pipe on +Z side (right side of scooter facing -X -> wait: front is +X, right side is +Z!)
    pipe = make_tube_along_points([(-0.22, 0.22, 0.17), (-0.45, 0.24, 0.22), (-0.78, 0.31, 0.22)], 0.032, 12)
    shield_ex = xform_geom(make_box(0.32, 0.09, 0.03), mat_trs(t=(-0.60, 0.28, 0.25), rz=0.18))
    builder.add_mesh_node("Scooter_Exhaust", [(pipe, mats["dark_metal"]), (shield_ex, mats["chrome"])], parent_idx=grp)

    # Kickstand (touching y=0.0)
    stand = make_tube_along_points([(-0.08, 0.18, -0.14), (-0.18, 0.01, -0.24)], 0.013, 8)
    foot = make_box(0.06, 0.02, 0.06, cx=-0.18, cy=0.01, cz=-0.24)
    builder.add_mesh_node("Scooter_Kickstand", [(merge_geoms([stand, foot]), mats["dark_metal"])], parent_idx=grp)


def build_streetlamp(builder, x, z, mats, base_y=0.15):
    grp = builder.add_group_node("StreetLamp_Group", translation=(x, base_y, z))
    # Flange base: 0 .. 0.35m
    flange = make_cylinder(0.18, 0.14, 0.06, 20, cy=0.03)
    plinth = make_cylinder(0.11, 0.09, 0.35, 20, cy=0.20)
    builder.add_mesh_node("StreetLamp_Base", [(merge_geoms([flange, plinth]), mats["lamp_pole"])], parent_idx=grp)
    # Tapered pole: 0.35 .. 4.15m
    pole = make_cylinder(0.075, 0.045, 3.80, 20, cy=2.25)
    builder.add_mesh_node("StreetLamp_Pole", [(pole, mats["lamp_pole"])], parent_idx=grp)
    # Electrical box attached to pole
    box = make_box(0.16, 0.32, 0.12, cx=0.0, cy=1.45, cz=-0.10)
    builder.add_mesh_node("StreetLamp_ControlBox", [(box, mats["alloy"])], parent_idx=grp)
    # Curved arm extending toward +Z (over road)
    arm_pts = [(0.0, 4.10, 0.0), (0.0, 4.34, 0.25), (0.0, 4.46, 0.65), (0.0, 4.48, 1.15)]
    arm = make_tube_along_points(arm_pts, 0.034, 14)
    builder.add_mesh_node("StreetLamp_Arm", [(arm, mats["lamp_pole"])], parent_idx=grp)
    # LED Lamp Fixture
    hood = make_box(0.28, 0.08, 0.56, cx=0.0, cy=4.50, cz=1.36)
    emitter = make_box(0.22, 0.02, 0.44, cx=0.0, cy=4.455, cz=1.36)
    builder.add_mesh_node("StreetLamp_Fixture", [(hood, mats["dark_metal"]), (emitter, mats["lamp_glow"])], parent_idx=grp)


def main():
    b = GLBBuilder()

    # Textures & Materials
    tex_sidewalk = b.add_texture(make_sidewalk_tex())
    tex_asphalt = b.add_texture(make_asphalt_tex())
    tex_post_g = b.add_texture(make_postbox_tex((21, 118, 59)))
    tex_post_r = b.add_texture(make_postbox_tex((198, 40, 40)))

    mats = {
        "sidewalk": b.add_material("SidewalkBrick", (1, 1, 1, 1), 0.0, 0.85, tex_idx=tex_sidewalk),
        "concrete": b.add_material("CurbConcrete", (0.72, 0.72, 0.70, 1.0), 0.0, 0.88),
        "curb_red": b.add_material("CurbRed", (0.80, 0.18, 0.18, 1.0), 0.0, 0.82),
        "curb_yellow": b.add_material("CurbYellow", (0.92, 0.72, 0.12, 1.0), 0.0, 0.78),
        "tactile": b.add_material("TactileYellow", (0.95, 0.76, 0.10, 1.0), 0.0, 0.68),
        "asphalt": b.add_material("AsphaltRoad", (1, 1, 1, 1), 0.0, 0.94, tex_idx=tex_asphalt),
        "road_line": b.add_material("RoadLineWhite", (0.92, 0.93, 0.94, 1.0), 0.0, 0.75),
        "post_green": b.add_material("PostboxGreen", (0.08, 0.46, 0.23, 1.0), 0.25, 0.38),
        "post_red": b.add_material("PostboxRed", (0.78, 0.16, 0.16, 1.0), 0.25, 0.38),
        "plaque_green": b.add_material("PlaqueGreen", (1, 1, 1, 1), 0.15, 0.35, tex_idx=tex_post_g),
        "plaque_red": b.add_material("PlaqueRed", (1, 1, 1, 1), 0.15, 0.35, tex_idx=tex_post_r),
        "dark_metal": b.add_material("DarkMetal", (0.14, 0.16, 0.18, 1.0), 0.75, 0.42),
        "lamp_pole": b.add_material("GalvanizedPole", (0.45, 0.49, 0.53, 1.0), 0.82, 0.36),
        "lamp_glow": b.add_material("LampLED", (1.0, 0.95, 0.80, 1.0), 0.0, 0.2, emissive=(1.0, 0.92, 0.70)),
        "scooter_paint": b.add_material("ScooterPearlBlue", (0.18, 0.44, 0.68, 1.0), 0.35, 0.24),
        "rubber": b.add_material("TireRubber", (0.09, 0.09, 0.10, 1.0), 0.02, 0.88),
        "alloy": b.add_material("WheelAlloy", (0.75, 0.78, 0.82, 1.0), 0.85, 0.28),
        "chrome": b.add_material("Chrome", (0.88, 0.90, 0.92, 1.0), 0.95, 0.15),
        "dark_plastic": b.add_material("ScooterPlastic", (0.14, 0.15, 0.17, 1.0), 0.05, 0.65),
        "leather": b.add_material("SeatLeather", (0.12, 0.10, 0.10, 1.0), 0.05, 0.55),
        "headlight": b.add_material("HeadlightGlass", (0.98, 0.98, 0.92, 1.0), 0.1, 0.1, emissive=(0.95, 0.92, 0.75)),
        "taillight": b.add_material("TaillightRed", (0.9, 0.1, 0.1, 1.0), 0.1, 0.2, emissive=(0.65, 0.05, 0.05)),
    }

    # 1. Sidewalk & Road
    sw_box = make_box(5.2, 0.15, 2.8, cx=0.0, cy=0.075, cz=-0.6, uv_scale=(2.0, 2.0))
    b.add_mesh_node("Sidewalk_Base", [(sw_box, mats["sidewalk"])])

    # Curb segments along Z=0.75..0.85
    curb_red_geoms, curb_gray_geoms = [], []
    for k in range(10):
        cx = -2.34 + k * 0.52
        box = make_box(0.51, 0.152, 0.12, cx=cx, cy=0.076, cz=0.80)
        if k < 5:
            curb_red_geoms.append(box)
        else:
            curb_gray_geoms.append(box)
    b.add_mesh_node("Sidewalk_Curb", [(merge_geoms(curb_red_geoms), mats["curb_red"]), (merge_geoms(curb_gray_geoms), mats["concrete"])])

    # Tactile paving strip on sidewalk
    tactiles = []
    for k in range(12):
        tx = -2.2 + k * 0.40
        tactiles.append(make_box(0.38, 0.012, 0.34, cx=tx, cy=0.156, cz=-0.72))
        for r in range(3):
            tactiles.append(make_box(0.34, 0.008, 0.03, cx=tx, cy=0.164, cz=-0.82 + r * 0.10))
    b.add_mesh_node("Sidewalk_TactilePaving", [(merge_geoms(tactiles), mats["tactile"])])

    # Road Asphalt + white lane edge line + storm drain
    road_box = make_box(5.2, 0.08, 2.3, cx=0.0, cy=-0.04, cz=1.95, uv_scale=(2.0, 2.0))
    white_line = make_box(5.2, 0.006, 0.10, cx=0.0, cy=0.003, cz=1.05)
    b.add_mesh_node("Road_Asphalt", [(road_box, mats["asphalt"]), (white_line, mats["road_line"])])

    grate_bars = [make_box(0.60, 0.02, 0.34, cx=1.55, cy=0.005, cz=1.02)]
    for k in range(7):
        grate_bars.append(make_box(0.03, 0.025, 0.30, cx=1.31 + k * 0.08, cy=0.008, cz=1.02))
    b.add_mesh_node("Storm_Drain_Grate", [(merge_geoms(grate_bars), mats["dark_metal"])])

    # 2. Green & Red Taiwanese Postboxes (height 1.20m on sidewalk y=0.15)
    build_postbox(b, "Postbox_Green", -1.25, -0.05, mats["post_green"], mats["dark_metal"], mats["plaque_green"], base_y=0.15)
    build_postbox(b, "Postbox_Red", -0.78, -0.05, mats["post_red"], mats["dark_metal"], mats["plaque_red"], base_y=0.15)

    # 3. Taiwanese Scooter parked on road near curb (y=0.0)
    build_scooter(b, 0.38, 1.55, 0.08, mats)

    # 4. Corner Street Lamp on sidewalk (y=0.15)
    build_streetlamp(b, 1.65, -1.15, mats, base_y=0.15)

    b.save_glb(GLB_PATH)
    total_tris = sum(n["triangles"] for n in b.stats_nodes)
    print(f"Saved {GLB_PATH} ({GLB_PATH.stat().st_size} bytes), nodes={len(b.stats_nodes)}, tris={total_tris}")


if __name__ == "__main__":
    main()
