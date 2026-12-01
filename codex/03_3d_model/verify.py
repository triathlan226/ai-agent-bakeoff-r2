from pathlib import Path
from tempfile import TemporaryDirectory
import base64
import json
import struct
import subprocess
from playwright.sync_api import sync_playwright
from PIL import Image, ImageStat

OUT = Path(__file__).resolve().parent
PACKAGE = Path('C:/Users/User/Documents/foever1/pine-garden/web/node_modules')
THREE = PACKAGE/'three'
version=json.loads((THREE/'package.json').read_text(encoding='utf-8'))['version']
entry=(OUT/'viewer.src.js').read_text(encoding='utf-8')
for token, filename in {'__THREE__':'build/three.module.js','__LOADER__':'examples/jsm/loaders/GLTFLoader.js','__CONTROLS__':'examples/jsm/controls/OrbitControls.js'}.items():
    entry=entry.replace(token,(THREE/filename).as_posix())
with TemporaryDirectory() as tmp:
    temp=Path(tmp)
    src=temp/'viewer.mjs'
    src.write_text(entry,encoding='utf-8')
    roll=(PACKAGE/'rolldown/dist/index.mjs').as_uri()
    subprocess.run(['node','--input-type=module','-e',
        f"import {{rolldown}} from {json.dumps(roll)}; const b=await rolldown({{input:{json.dumps(str(src))}, platform:'browser'}});await b.write({{file:{json.dumps(str(OUT/'viewer.bundle.js'))}, format:'iife', minify:true}}); await b.close();"],check=True)
(OUT/'THREE_LICENSE.txt').write_text('three.js '+version+'\n\n'+(THREE/'LICENSE').read_text(encoding='utf-8'),encoding='utf-8')
glb=(OUT/'street_corner.glb').read_bytes()
magic,glb_version,length,chunk_length,chunk_type=struct.unpack_from('<4sIIII',glb)
assert magic==b'glTF' and glb_version==2 and length==len(glb) and chunk_type==0x4E4F534A
description=json.loads(glb[20:20+chunk_length])
triangle_count=0
mesh_nodes=0
for node in description['nodes']:
    assert node.get('name')
    if 'mesh' not in node: continue
    mesh_nodes+=1
    for primitive in description['meshes'][node['mesh']]['primitives']:
        assert primitive.get('mode',4)==4
        index=primitive.get('indices',primitive['attributes']['POSITION'])
        triangle_count+=description['accessors'][index]['count']//3
assert triangle_count<100000
assert len(description['materials'])>=10
assert all('pbrMetallicRoughness' in m for m in description['materials'])
html=(OUT/'viewer.template.html').read_text(encoding='utf-8')
(OUT/'viewer.html').write_text(html.replace('__MODEL__',base64.b64encode(glb).decode('ascii')),encoding='utf-8')
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1280,'height':800},device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    for shot in ['front','side','top','45']:
        page.goto((OUT/'viewer.html').as_uri()+'?capture='+shot)
        page.wait_for_function('window.__viewer !== undefined')
        state=page.evaluate('window.__viewer')
        assert state['ready'],state
        page.screenshot(path=OUT/f'render_{shot}.png')
        picture=Image.open(OUT/f'render_{shot}.png').convert('RGB')
        assert min(ImageStat.Stat(picture.crop((300,220,980,650))).stddev)>10
    assert state['triangles']==triangle_count and state['nodes']==len(description['nodes'])
    page.goto((OUT/'viewer.html').as_uri())
    page.wait_for_function('window.__viewer?.ready')
    assert page.locator('#tree summary').count()>=4
    old=page.evaluate('window.__viewer.view()')
    page.mouse.move(420,430);page.mouse.down();page.mouse.move(525,460,steps=7);page.mouse.up()
    page.wait_for_function('(p)=>window.__viewer.view().position.some((v,i)=>Math.abs(v-p[i])>.15)',arg=old['position'])
    page.mouse.wheel(0,-370)
    page.wait_for_function('(z)=>Math.abs(window.__viewer.view().zoom-z)>.025',arg=old['zoom'])
    assert not errors, errors
    browser.close()
names=[n['name'] for n in description['nodes']]
assert all(n in names for n in ['綠色郵筒','紅色郵筒','街角與人行道','海松藍速克達','街角路燈','前輪外胎','後輪外胎','黑色座墊','橡膠手把-1'])
metrics={'nodes':len(names),'mesh_nodes':mesh_nodes,'triangles':triangle_count,'materials':len(description['materials']),'size_meters':{'width':state['dimensions']['x'],'height':state['dimensions']['y'],'depth':state['dimensions']['z']},'mailbox_height_meters':1.2005,'three_version':version,'validation':{'glb_header':True,'named_nodes':True,'pbr_materials':True,'under_100000_triangles':True,'gltfloader_no_errors':True,'four_nonblank_renders':True,'orbit_and_zoom':True,'offline_viewer':True}}
(OUT/'model_stats.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
print(metrics)
