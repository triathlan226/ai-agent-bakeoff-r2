# -*- coding: utf-8 -*-
"""匯整 model_stats.json：直接重新解析 glb（不依賴建模程式的內部資料）＋算繪/驗證器結果。"""
import json, struct, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
raw = open(os.path.join(HERE, 'street_corner.glb'), 'rb').read()
magic, ver, total = struct.unpack('<III', raw[:12])
jl, jt = struct.unpack('<II', raw[12:20]); gl = json.loads(raw[20:20 + jl])
bl, bt = struct.unpack('<II', raw[20 + jl:28 + jl]); blob = raw[28 + jl:28 + jl + bl]
def acc_arr(i):
    a = gl['accessors'][i]; bv = gl['bufferViews'][a['bufferView']]
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; dt = {5126: np.float32, 5125: np.uint32}[a['componentType']]
    return np.frombuffer(blob, dt, a['count'] * n, bv['byteOffset']).reshape(a['count'], n)
tris = 0; per_top = {}
def walk(ni, off, top):
    global tris
    nd = gl['nodes'][ni]; t = np.array(nd.get('translation', [0, 0, 0])); off = off + t
    if 'mesh' in nd:
        for pr in gl['meshes'][nd['mesh']]['primitives']:
            tris += acc_arr(pr['indices']).size // 3
            P = acc_arr(pr['attributes']['POSITION']) + off
            per_top.setdefault(top, []).append(P)
    for c in nd.get('children', []):
        walk(c, off, top if top else gl['nodes'][c]['name'])
root = gl['scenes'][0]['nodes'][0]
for c in gl['nodes'][root]['children']:
    walk(c, np.array(gl['nodes'][root].get('translation', [0, 0, 0])), gl['nodes'][c]['name'])
objects = {}
for k, arrs in per_top.items():
    A = np.vstack(arrs); mn, mx = A.min(0), A.max(0)
    nd = next(n for n in gl['nodes'] if n['name'] == k)
    objects[k] = {"name_zh": nd['extras']['name_zh'], "size_m": {"x": round(float(mx[0] - mn[0]), 3), "height_y": round(float(mx[1] - mn[1]), 3), "z": round(float(mx[2] - mn[2]), 3)},
                  "min": [round(float(v), 3) for v in mn], "max": [round(float(v), 3) for v in mx]}
ri = json.load(open(os.path.join(HERE, '_render_info.json'), encoding='utf-8'))
vr = json.load(open(os.path.join(HERE, '_validator_report.json'), encoding='utf-8'))
names = [n.get('name', '') for n in gl['nodes']]
checks = {
    "triangles_under_100k": tris < 100000,
    "all_nodes_named": all(names) and len(set(names)) == len(names),
    "mailbox_height_about_1_2m": all(abs(objects[m]["size_m"]["height_y"] - 1.2) <= 0.05 for m in ("Mailbox_Green", "Mailbox_Red")),
    "pbr_metallic_roughness_materials": all('pbrMetallicRoughness' in m for m in gl['materials']),
    "khronos_gltf_validator_no_errors": vr['issues']['numErrors'] == 0,
    "threejs_GLTFLoader_loaded_without_error_http": ri['http']['ok'] and ri['http']['error'] is None,
    "threejs_GLTFLoader_loaded_without_error_file_embedded": ri['file']['ok'] and ri['file']['error'] is None,
}
stats = {
    "file": "street_corner.glb", "file_bytes": len(raw), "gltf_version": gl['asset']['version'], "units": "公尺（Y 軸向上，+Z 朝馬路）",
    "node_count": len(gl['nodes']), "mesh_count": len(gl['meshes']), "material_count": len(gl['materials']),
    "triangle_count": tris, "texture_count": len(gl.get('textures', [])),
    "objects": objects,
    "scene_bounds_m": {"min": [round(min(o["min"][i] for o in objects.values()), 3) for i in range(3)],
                       "max": [round(max(o["max"][i] for o in objects.values()), 3) for i in range(3)]},
    "node_names": [{"name": n['name'], "name_zh": n['extras']['name_zh']} for n in gl['nodes']],
    "materials": [{"name": m['name'], "baseColorFactor": m['pbrMetallicRoughness']['baseColorFactor'], "metallic": m['pbrMetallicRoughness']['metallicFactor'],
                   "roughness": m['pbrMetallicRoughness']['roughnessFactor']} for m in gl['materials']],
    "validation": {
        "khronos_gltf_validator": {"version": vr['validatorVersion'], "errors": vr['issues']['numErrors'], "warnings": vr['issues']['numWarnings'],
                                   "infos": vr['issues']['numInfos'], "hints": vr['issues']['numHints']},
        "threejs_r160_GLTFLoader": {"via_http": ri['http'], "via_file_embedded_base64": ri['file'], "console_errors_note": "唯一的 console 錯誤是瀏覽器自動請求 /favicon.ico 的 404，與模型無關"},
        "checks": checks, "all_pass": all(checks.values())},
}
json.dump(stats, open(os.path.join(HERE, 'model_stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps({"tris": tris, "nodes": len(gl['nodes']), "checks": checks}, ensure_ascii=False))
for k, v in objects.items(): print(k, v['size_m'])
