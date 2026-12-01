import bpy
import math
from mathutils import Vector
from pathlib import Path

OUT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def pbr(name, color, rough=.58, metal=0, glow=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    rgb = tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))
    bsdf.inputs['Base Color'].default_value = (*rgb,1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if glow:
        bsdf.inputs['Emission Color'].default_value = (*rgb,1)
        bsdf.inputs['Emission Strength'].default_value = glow
    return mat

stone=pbr('花崗岩','dcbba2')
tile=pbr('水泥地磚','c6a48f')
tile_alt=pbr('地磚淺色','d8b9a2')
edge=pbr('洗石子緣石','a6a5a1')
road=pbr('細粒瀝青','414a4d',.92)
plinth=pbr('街角基座','465459')
stripe=pbr('斑馬線白漆','e5d7b5',.85)
yellow=pbr('警示導盲磚','d7a35d')
green=pbr('綠色烤漆','157858',.32,.18)
red=pbr('紅色烤漆','c64243',.31,.15)
cream=pbr('郵字象牙白','fff1cd',.39)
dark=pbr('石墨色零件','252e33',.65)
tire=pbr('消光橡膠','141b22',.92)
metal=pbr('霧銀合金','b6c2c5',.31,.59)
frame=pbr('深灰鑄件','687886',.47,.47)
teal=pbr('海松藍烤漆','3d818b',.24,.25)
sea=pbr('車體深藍烤漆','28535f',.32,.22)
lamp=pbr('燈座塗裝','394a49',.49,.35)
lit=pbr('暖白燈罩','fff3c0',.35,0,.55)
tail=pbr('紅色尾燈','d94841',.24,0,.25)
blind=pbr('地磚排水縫','343f41',.87)
amber=pbr('方向燈','ffb752',.33,0,.24)

def parent(name):
    obj=bpy.data.objects.new(name,None)
    scene.collection.objects.link(obj)
    return obj

def setup(obj,name,mat,group):
    obj.name=name
    if mat:
        obj.data.materials.append(mat)
    if group:
        obj.parent=group
    return obj

def corners(obj, amount, seg=2):
    if amount:
        bevel=obj.modifiers.new('倒角','BEVEL')
        bevel.width=amount
        bevel.segments=seg
        normals=obj.modifiers.new('加權法線','WEIGHTED_NORMAL')
        normals.keep_sharp=True

def cub(name,loc,dims,mat,group=None,bevel=.01,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    obj=bpy.context.object
    obj.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.rotation_euler.z=rot
    corners(obj,bevel)
    return setup(obj,name,mat,group)

def ell(name,loc,dims,mat,group=None,rot=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,location=loc)
    obj=bpy.context.object
    obj.scale=tuple(d/2 for d in dims)
    obj.rotation_euler.y=rot
    for poly in obj.data.polygons: poly.use_smooth=True
    return setup(obj,name,mat,group)

def rod(name,a,b,r,mat,group=None,sides=16):
    d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=r,depth=d.length,location=(Vector(a)+Vector(b))*.5)
    obj=bpy.context.object
    obj.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for poly in obj.data.polygons:
        poly.use_smooth=len(poly.vertices)==4
    corners(obj,min(r*.16,.009),1)
    return setup(obj,name,mat,group)

def loft(name,y,stations,mat,group):
    verts=[]; faces=[]; n=20
    for x,z,w,h in stations:
        for i in range(n):
            t=i*math.tau/n
            verts.append((x,y+w*math.cos(t),z+h*math.sin(t)))
    faces.append(tuple(reversed(range(n))))
    for c in range(len(stations)-1):
        for i in range(n):
            j=(i+1)%n
            faces.append((c*n+i,c*n+j,(c+1)*n+j,(c+1)*n+i))
    faces.append(tuple(range((len(stations)-1)*n,len(stations)*n)))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    for poly in mesh.polygons: poly.use_smooth=len(poly.vertices)==4
    return setup(obj,name,mat,group)

def label(x,y,z,group):
    font=bpy.data.fonts.load('C:/Windows/Fonts/NotoSansTC-VF.ttf',check_existing=True)
    bpy.ops.object.text_add(location=(x,y,z),rotation=(math.pi/2,0,0))
    obj=bpy.context.object
    obj.data.body='郵';obj.data.align_x='CENTER';obj.data.align_y='CENTER'
    obj.data.font=font;obj.data.size=.245;obj.data.extrude=.0012;obj.data.resolution_u=4
    bpy.ops.object.convert(target='MESH')
    assert len(bpy.context.object.data.vertices)>20
    return setup(bpy.context.object,'立體郵字',cream,group)

sidewalk=parent('街角與人行道')
cub('街角切片基座',(0,0,-.22),(6.4,4.3,.40),plinth,sidewalk,.09)
cub('瀝青路面',(0,-.83,-.015),(6.32,2.59,.086),road,sidewalk,.035)
cub('人行道水泥底座',(0,1.28,.064),(6.29,1.69,.195),stone,sidewalk,.035)
for j in range(4):
    for i in range(15):
        cub(f'人行道地磚 {j+1:02d}-{i+1:02d}',(-2.94+i*.42,.63+j*.416,.166),(.408,.405,.039),tile_alt if (i+2*j)%6<2 else tile,sidewalk,.006)
for i in range(14):
    cub(f'路緣石 {i+1:02d}',(-2.951+i*.453,.374,.099),(.446,.135,.22),edge,sidewalk,.013)
for i in range(5):
    cub(f'行穿線 {i+1}',(1.10+i*.391,-1.60,.031),(.21,1.0,.008),stripe,sidewalk,.006)
for i in range(3):
    cub(f'導盲磚 {i+1}',(2.15+i*.31,.622,.188),(.296,.382,.034),yellow,sidewalk,.009)
    for j in range(3):
        for k in range(3):
            ell(f'導盲磚凸點 {i+1}-{j+1}-{k+1}',(2.15+i*.31+(j-1)*.083,.622+(k-1)*.094,.208),(.046,.046,.013),yellow,sidewalk)
cub('排水格柵框',(-2.55,.174,.031),(.60,.225,.017),frame,sidewalk,.016)
for j in range(8):
    cub(f'排水格柵開口 {j+1}',(-2.787+j*.067,.174,.043),(.037,.166,.013),blind,sidewalk,.006)

for name,x,material in [('綠色郵筒',-1.92,green),('紅色郵筒',-.93,red)]:
    box=parent(name)
    y=1.22; z=.187
    cub('底座',(x,y,z+.06),(.68,.54,.12),material,box,.045)
    cub('郵筒主體',(x,y,z+.59),(.605,.48,1.08),material,box,.108)
    cub('弧形頂蓋',(x,y,z+1.117),(.647,.51,.167),material,box,.079)
    cub('投信口框',(x,y-.239,z+.955),(.41,.034,.081),dark,box,.011)
    cub('投信口遮雨沿',(x,y-.265,z+.991),(.43,.097,.029),material,box,.012)
    cub('下方取件門',(x,y-.237,z+.31),(.447,.037,.37),material,box,.036)
    cub('門縫嵌條',(x,y-.258,z+.23),(.37,.009,.012),dark,box,.004)
    rod('門鎖鎖芯',(x+.14,y-.269,z+.37),(x+.14,y-.257,z+.37),.022,metal,box)
    label(x,y-.265,z+.678,box)

scooter=parent('海松藍速克達')
sy=-.63
for kind,x in [('後',-.35),('前',.92)]:
    group=parent(kind+'輪組');group.parent=scooter
    z=.307
    bpy.ops.mesh.primitive_torus_add(major_segments=36,minor_segments=12,location=(x,sy,z),major_radius=.214,minor_radius=.057,rotation=(math.pi/2,0,0))
    tor=bpy.context.object
    for poly in tor.data.polygons: poly.use_smooth=True
    setup(tor,kind+'輪外胎',tire,group)
    rod(kind+'輪輪圈',(x,sy-.056,z),(x,sy+.056,z),.172,frame,group,32)
    rod(kind+'輪輪轂',(x,sy-.087,z),(x,sy+.087,z),.105,metal,group,24)
    for i in range(6):
        t=i*math.tau/6
        a=(x+.063*math.cos(t),sy-.093,z+.063*math.sin(t))
        b=(x+.145*math.cos(t+.15),sy-.093,z+.145*math.sin(t+.15))
        rod(f'{kind}輪輻條 {i+1}',a,b,.012,dark,group)
loft('流線後車殼',sy,[(-.74,.63,.08,.065),(-.64,.66,.23,.15),(-.45,.665,.26,.19),(-.16,.637,.269,.183),(.065,.58,.234,.148),(.23,.51,.12,.10)],teal,scooter)
loft('車腹側裙',sy,[(-.48,.46,.15,.073),(-.22,.431,.218,.08),(.18,.417,.231,.065),(.55,.438,.199,.081),(.74,.53,.159,.093)],sea,scooter)
loft('黑色座墊',sy,[(-.69,.825,.045,.04),(-.60,.847,.18,.049),(-.35,.858,.223,.056),(-.02,.846,.198,.059),(.16,.795,.131,.044),(.18,.775,.048,.024)],dark,scooter)
ell('前擋風板',(0.70,sy,.69),(.38,.43,.54),teal,scooter,-.22)
ell('前輪土除',(.945,sy,.534),(.55,.252,.16),teal,scooter,-.09)
ell('頭燈座',(.745,sy,1.04),(.39,.383,.188),sea,scooter,-.24)
ell('透明頭燈',(.902,sy,1.042),(.105,.272,.101),lit,scooter)
ell('後方向燈與尾燈',(-.697,sy,.709),(.113,.352,.103),tail,scooter)
ell('前方向燈左',(.829,sy-.157,.743),(.072,.11,.075),amber,scooter)
ell('前方向燈右',(.829,sy+.157,.743),(.072,.11,.075),amber,scooter)
cub('防滑腳踏板',(.34,sy,.477),(.54,.363,.043),dark,scooter,.021)
for j in range(7):
    cub(f'腳踏板防滑紋 {j+1}',(.14+j*.061,sy,.502),(.016,.33,.009),frame,scooter,.003)
for side in (-1,1):
    rod('前叉'+str(side),(.92,sy+side*.087,.31),(.683,sy+side*.105,.855),.036,metal,scooter)
    rod('手把橫管'+str(side),(.7,sy,1.018),(.59,sy+side*.273,1.063),.024,frame,scooter)
    rod('橡膠手把'+str(side),(.595,sy+side*.226,1.06),(.57,sy+side*.343,1.06),.038,dark,scooter)
    rod('後視鏡固定桿'+str(side),(.61,sy+side*.203,1.069),(.653,sy+side*.345,1.329),.013,metal,scooter)
    ell('後視鏡外殼'+str(side),(.65,sy+side*.364,1.338),(.081,.154,.106),dark,scooter)
    ell('後視鏡面'+str(side),(.612,sy+side*.364,1.338),(.015,.121,.082),metal,scooter)
ell('排氣管護蓋',(-.31,sy-.231,.354),(.61,.132,.104),frame,scooter,.09)
rod('停車支架',(.08,sy,.42),(-.09,sy-.24,.036),.022,dark,scooter)
cub('空白尾牌座',(-.728,sy,.537),(.034,.188,.108),dark,scooter,.01)

streetlight=parent('街角路燈')
x,y=2.43,1.31
rod('路燈基礎',(x,y,.185),(x,y,.297),.171,frame,streetlight,24)
rod('強化下桿',(x,y,.288),(x,y,.92),.082,lamp,streetlight)
rod('路燈主桿',(x,y,.83),(x,y,3.34),.059,lamp,streetlight,24)
for i in range(9):
    t1=i*math.pi/18;t2=(i+1)*math.pi/18
    a=(x,y- .62*(1-math.cos(t1)),3.34+.62*math.sin(t1))
    b=(x,y- .62*(1-math.cos(t2)),3.34+.62*math.sin(t2))
    rod(f'彎臂 {i+1}',a,b,.049,lamp,streetlight)
ell('燈具外殼',(x,y-.73,3.967),(.297,.52,.132),lamp,streetlight)
ell('暖白燈罩',(x,y-.742,3.918),(.207,.381,.055),lit,streetlight)

bpy.ops.export_scene.gltf(filepath=str(OUT/'street_corner.glb'),export_format='GLB',export_yup=True,export_apply=True)
