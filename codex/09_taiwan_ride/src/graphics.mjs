import * as T from 'three';
import {at,clamp,length,mix,signalPhase,spanHas,tunnel} from './route.mjs';
import {geos,seeded,stamp,transformPoint} from './geometry.mjs';
import {buildWorld} from './world.mjs';

const bloomColors={red:'#ff563a',amber:'#ffb347',green:'#54ee9a'};
const daylightColors={upper:new T.Color('#7daab8'),rim:new T.Color('#c3d7c3'),sea:new T.Color('#428899'),sun:new T.Color('#fff0c0')};
const nightColors={upper:new T.Color('#142338'),rim:new T.Color('#364756'),sea:new T.Color('#203c4c'),sun:new T.Color('#b8ccdf')};
const rainColors={upper:new T.Color('#637e8b'),rim:new T.Color('#a0b4ad'),sea:new T.Color('#507485')};
const fogColors={upper:new T.Color('#a7b8b7'),rim:new T.Color('#d5dbca'),sea:new T.Color('#7f9d9a')};

const speedTrail=seeded(122315);
const rainSeeds=Array.from({length:155},()=>({x:speedTrail(),y:speedTrail(),v:.48+speedTrail()*.73,d:.13+speedTrail()*.87}));

function sky(scene){
 const uniforms={high:{value:new T.Color()},low:{value:new T.Color()},disk:{value:new T.Color()},
  direction:{value:new T.Vector3(-.62,.20,.72).normalize()},sunVisible:{value:1},night:{value:0},clouds:{value:.30},clock:{value:0}};
 const mesh=new T.Mesh(new T.SphereGeometry(1260,27,15),new T.ShaderMaterial({
  uniforms,side:T.BackSide,depthWrite:false,fog:false,
  vertexShader:'varying vec3 ray;void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec3 ray;uniform vec3 high,low,direction,disk;uniform float sunVisible,night,clouds,clock;\nfloat H(vec2 p){ vec3 r=fract(vec3(p.xyx)*.1031);r+=dot(r,r.yzx+33.33);return fract((r.x+r.y)*r.z); }\nvoid main(){vec3 d=normalize(ray);float h=smoothstep(-.05,.60,d.y);vec3 c=mix(low,high,h);float a=length(d-direction);c+=disk*exp(-a*8.)*.37*sunVisible;c=mix(c,disk,sunVisible*(1.-smoothstep(.045,.048,a)));vec2 grid=d.xz*174.+d.y*34.;float n=H(floor(grid));float star=smoothstep(.975,1.,n)*exp(-length(fract(grid)-.5)*14.);c+=vec3(.36,.49,.68)*star*smoothstep(.04,.44,d.y)*night;float s=sin(d.x*9.+d.z*7.+clock*.014)*.64+sin(d.x*23.-d.z*10.)*.25;float line=1.-smoothstep(.009,.042,abs(d.y-.12-s*.027));float band=1.-smoothstep(.007,.039,abs(d.y-.165+s*.019));c+=vec3(.24,.20,.146)*clouds*max(0.,s+.4)*(line*.58+band*.3);gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}'
 }));
 mesh.frustumCulled=false;
 mesh.renderOrder=-30;
 scene.add(mesh);
 return {mesh,uniforms};
}
function makeRider(scene){
 const root=new T.Group(), lean=new T.Group();
 root.add(lean); scene.add(root);
 const panel=new T.MeshLambertMaterial({color:'#57a69a',flatShading:true});
 const trim=new T.MeshLambertMaterial({color:'#31565b',flatShading:true});
 const seat=new T.MeshLambertMaterial({color:'#343c3e',flatShading:true});
 const milk=new T.MeshLambertMaterial({color:'#ece0bb',flatShading:true});
 const jersey=new T.MeshLambertMaterial({color:'#b57351',flatShading:true});
 const visor=new T.MeshLambertMaterial({color:'#304e59',flatShading:true});
 const rack=new T.MeshLambertMaterial({color:'#a58f69',flatShading:true});
 const rubber=new T.MeshLambertMaterial({color:'#23292c',flatShading:true});
 const alloy=new T.MeshLambertMaterial({color:'#879796',flatShading:true});
 const rear=new T.MeshBasicMaterial({color:'#d3554d'});
 const front=new T.MeshBasicMaterial({color:'#e7dac2'});
 const turnSignal=new T.MeshBasicMaterial({color:'#eda661'});
 const shadowMat=new T.MeshBasicMaterial({color:'#263b38',transparent:true,opacity:.28,depthWrite:false});
 const shadow=new T.Mesh(geos.disc,shadowMat);
 root.add(shadow);shadow.scale.set(2.63,.012,4.61);shadow.position.y=.13;
 function part(geom,mat,x,y,z,sx,sy,sz,ry=0,rx=0,rz=0){
  const mesh=new T.Mesh(geos[geom],mat);
  mesh.position.set(x,y,z);mesh.scale.set(sx,sy,sz);mesh.rotation.set(rx,ry,rz);
  lean.add(mesh);return mesh;
 }
 const wheels=[];
 for(const z of [-1.22,1.22]){
  const hub=new T.Group();hub.position.set(0,.47,z);lean.add(hub);
  for(const [mat,thick,d] of [[rubber,.35,.92],[alloy,.40,.59],[trim,.43,.26]]){
   const disk=new T.Mesh(geos.disc,mat);
   disk.scale.set(d,thick,d);disk.rotation.z=Math.PI*.5;hub.add(disk);
  }
  for(const x of [-.22,.22])for(let i=0;i<6;i++){
   const a=i*Math.PI/3;
   const spoke=new T.Mesh(geos.box,rubber);spoke.position.set(x,Math.sin(a)*.205,Math.cos(a)*.205);
   spoke.scale.set(.022,.08,.18);spoke.rotation.x=-a;hub.add(spoke);
  }
  wheels.push(hub);
 }
 part('orb',panel,0,.93,-.67,1.31,.86,1.61);
 part('orb',trim,0,1.06,-1.03,1.33,.61,1.06);
 part('orb',panel,0,1.27,.91,1.18,1.59,.70,0,-.18);
 part('orb',panel,0,.91,1.23,1.04,.43,1.18);
 part('box',trim,0,.80,.26,.98,.21,1.23);
 part('orb',seat,0,1.48,-.61,1.07,.26,1.72);
 part('orb',panel,0,1.81,.95,.98,.41,.65);
 part('box',front,0,1.82,1.275,.56,.25,.035);
 part('box',rear,0,1.145,-1.65,.74,.22,.076);
 part('box',milk,0,.90,-1.68,.405,.19,.048);
 for(const x of [-.53,.53]){
  part('orb',turnSignal,x,1.13,-1.485,.20,.18,.19);
  part('box',alloy,x*.6,.64,1.10,.09,.87,.13,0,-.20);
  part('box',rack,x*.98,1.90,.79,.51,.09,.09);
  part('box',seat,x*1.27,1.90,.79,.245,.135,.13);
  part('box',alloy,x*1.12,2.09,.79,.063,.46,.081,0,0,-x*.63);
  part('orb',milk,x*1.33,2.32,.80,.29,.18,.11,.12);
  part('orb',jersey,x*.71,1.97,.31,.28,.34,.84,0,-.17,x*.17);
  part('orb',seat,x*.82,1.26,-.06,.25,.58,.96,0,.16);
  part('box',milk,x*.82,.99,.36,.21,.19,.42);
 }
 part('orb',jersey,0,2.10,-.44,.88,1.34,.81,0,-.21);
 part('orb',rack,0,2.17,-.85,.68,.80,.38);
 part('box',milk,0,2.23,-1.025,.52,.088,.033);
 part('orb',milk,0,2.89,-.25,.83,.81,.82);
 part('orb',visor,0,2.89,.124,.66,.32,.17);
 part('box',jersey,0,3.028,-.66,.35,.064,.029);
 part('box',rack,0,1.56,-1.26,.93,.16,.37);
 const groundLight=new T.SpotLight('#ffdc9e',0,46,.52,.52,1.55);
 scene.add(groundLight,groundLight.target);
 return {root,lean,shadow,shadowMat,wheels,front,rear,groundLight};
}

function makeTraffic(scene){
 const dark=new T.MeshLambertMaterial({color:'#ffffff',flatShading:true});
 const glow=new T.MeshBasicMaterial({color:'#ffffff'});
 const create=(kind,count,mat=dark)=>{
  const m=new T.InstancedMesh(geos[kind],mat,count);
  m.instanceMatrix.setUsage(T.DynamicDrawUsage);m.frustumCulled=false;scene.add(m);return m;
 };
 return {body:create('box',28),upper:create('box',28),glass:create('box',28),bumper:create('box',56),
  tire:create('box',112),lotGlow:create('box',112,glow), pad:create('disc',28,new T.MeshBasicMaterial({color:'#2c3d3b',transparent:true,opacity:.21,depthWrite:false})),};
}
function renderCars(visual,cars,darkness){
 for(const car of cars){
  const p=at(car.s,car.offset);
  const yaw=p.heading+(car.dir===1?0:Math.PI);
  const van=car.kind==='van',size=van?5.65:4.54,h=van?2.54:1.88,width=van?2.45:2.19;
  const part=(group,i,x,z,y,sx,sy,sz,col)=>{
   const o=transformPoint(p,yaw,x,z,y);
   stamp(visual[group],i,o.x,o.y,o.z,sx,sy,sz,yaw,0,0,col);
  };
  part('body',car.id,0,0,.93,width,1.03,size,car.color);
  part('upper',car.id,0,-.19,h-.11,width*.91,.17,size*(van?.77:.55),car.color);
  part('glass',car.id,0,-.19,h-.35,width*.87,h-1.17,size*(van?.745:.516),darkness>.55?'#395355':'#678989');
  part('pad',car.id,0,0,.133,width*1.4,.014,size*1.23,null);
  for(const [j,dir] of [-1,1].entries()){
   part('bumper',2*car.id+j,0,size*.494*dir,.57,width*.95,.18,.14,'#889692');
   for(const [k,side] of [-1,1].entries()){
    const n=car.id*4+j*2+k;
    part('tire',n,side*width*.47,dir*size*.30,.45,.27,.69,.69,'#283338');
    const tint=dir===1?(darkness>.35?'#fff2bd':'#dfd8bd'):(car.braking?'#ff2f35':darkness>.4?'#f45550':'#b97166');
    part('lotGlow',n,side*width*.34,size*.5*dir,.99,.35,.23,.09,tint);
   }
  }
 }
 for(const mesh of Object.values(visual)){
  mesh.instanceMatrix.needsUpdate=true;
  if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
 }
}
function rain(ctx,w,h,run,delta){
 ctx.clearRect(0,0,w,h);
 if(run.weather!=='rain')return;
 const gust=.017+run.player.speed*.00085;
 ctx.lineWidth=1;
 ctx.strokeStyle='rgba(222,240,244,.50)';
 ctx.beginPath();
 for(const drop of rainSeeds){
  drop.y=(drop.y+delta*drop.v*1.17)%1.07;
  drop.x=(drop.x+delta*gust+.01)%1.01;
  const x=drop.x*w,y=(drop.y-.06)*h;
  ctx.moveTo(x,y);
  ctx.lineTo(x-(6+run.player.speed*.12)*drop.d,y+(19+run.player.speed*.37)*drop.d);
 }
 ctx.stroke();
}
export function graphics(canvas,precip){
 const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',alpha:false});
 renderer.outputColorSpace=T.SRGBColorSpace;
 const context=renderer.getContext();
 const gpuInfo=context.getExtension('WEBGL_debug_renderer_info');
 const hardware=gpuInfo?context.getParameter(gpuInfo.UNMASKED_RENDERER_WEBGL):context.getParameter(context.RENDERER);
 const scene=new T.Scene();
 scene.fog=new T.FogExp2('#b8caaf',.0028);
 const skybox=sky(scene);
 const sun=new T.DirectionalLight('#f8e6b5',1.22);
 sun.position.set(-180,170,71);scene.add(sun);
 const ambient=new T.HemisphereLight('#efeecf','#809b9e',1.36);
 scene.add(ambient);
 const world=buildWorld(scene);
 const rider=makeRider(scene), vehicles=makeTraffic(scene);
 const camera=new T.PerspectiveCamera(61,1,.10,1440);
 const look=new T.Vector3(),desired=new T.Vector3(),target=new T.Vector3();
 const ctx=precip.getContext('2d');
 let scale=1, lastWidth=0,lastHeight=0,ready=false, darkness=0,previousRain='';
 const levels=[{name:'高',scale:1},{name:'中',scale:.85},{name:'低',scale:.70},{name:'精簡',scale:.56}];
 const shade=new T.Color();
 const lightColor=new T.Color('#ffc280');
 const skyTint=new T.Color();
 let level=0;
 const geometryState={drawCalls:0,triangles:0};
 function resize(choice=level){
  level=choice;scale=levels[level].scale;
  const w=Math.max(1,innerWidth),h=Math.max(1,innerHeight);
  const dpr=Math.min(devicePixelRatio||1,1.5);
  renderer.setPixelRatio(dpr*scale);
  renderer.setSize(w,h,false);
  camera.aspect=w/h;camera.fov=w/h<.85?69:w/h<1.4?64:59;
  camera.updateProjectionMatrix();
  if(w!==lastWidth||h!==lastHeight){
   precip.width=w;precip.height=h;lastWidth=w;lastHeight=h;
  }
 }
 resize();
 addEventListener('resize',()=>resize());
 function environment(run,delta){
  const hour=run.daylight;
  const brightness=clamp((Math.sin((hour-6)/12*Math.PI)+.12)*1.30,0,1);
  const sleepy=run.weather==='rain'?.61:run.weather==='fog'?.77:1;
  darkness=1-brightness*sleepy;
  const weather=run.weather==='rain'?rainColors:run.weather==='fog'?fogColors:daylightColors;
  const dusk=brightness*(1-brightness);
  const u=skybox.uniforms;
  u.high.value.copy(nightColors.upper).lerp(weather.upper,brightness);
  u.low.value.copy(nightColors.rim).lerp(weather.rim,brightness);
  shade.set('#ecb489');
  u.low.value.lerp(shade,dusk*.76*(run.weather==='clear'?1:.26));
  u.disk.value.copy(nightColors.sun).lerp(daylightColors.sun,brightness);
  const sunAngle=(hour-9)*.108;
  u.direction.value.set(-.77+.26*Math.sin(sunAngle),.16+.22*brightness, .68*Math.cos(sunAngle)).normalize();
  u.sunVisible.value=run.weather==='fog'?.1:run.weather==='rain'?.24:.93;
  u.night.value=1-brightness;u.clouds.value=run.weather==='clear'?.48:run.weather==='rain'?.11:.035;
  u.clock.value=run.time;
  scene.fog.color.copy(u.low.value);
  scene.fog.density=run.weather==='fog'?.0101:run.weather==='rain'?.0053:.00255;
  world.sea.sea.value.copy(nightColors.sea).lerp(weather.sea,brightness*.98);
  world.sea.horizon.value.copy(u.low.value);
  world.sea.clarity.value=scene.fog.density;
  world.sea.time.value=run.time;
  sun.color.copy(nightColors.sun).lerp(daylightColors.sun,brightness);
  sun.intensity=.24+brightness*1.28*sleepy;
  ambient.color.copy(u.low.value).lerp(daylightColors.sun,.19*brightness);
  ambient.groundColor.set(run.weather==='rain'?'#5b7781':'#80918a');
  ambient.intensity=.72+brightness*1.17;
  for(const mat of [world.batch.lamps,world.batch.windows]){
   if(mat){mat.emissive.copy(lightColor);mat.emissiveIntensity=darkness*(mat===world.batch.lamps?.62:.19);}
  }
  if(world.batch.roofLight){world.batch.roofLight.emissive.copy(lightColor);world.batch.roofLight.emissiveIntensity=.64+darkness*.21;}
  if(run.weather!==previousRain||run.weather==='rain')rain(ctx,precip.width,precip.height,run,delta);
  previousRain=run.weather;
 }
 function draw(run,mode,delta,playing){
  environment(run,delta);
  const p=run.player,t=run.time;
  const f=mode==='first';
  const inTunnel=spanHas(tunnel,p.s);
  const pitch=at(p.s+2.5).y-at(p.s-2.5).y;
  rider.root.position.set(p.x,p.y+.13,p.z);rider.root.rotation.y=p.heading;
  rider.lean.rotation.z=p.lean;
  rider.lean.rotation.x=clamp(-pitch/6,-.21,.22);
  for(const hub of rider.wheels){
   const rotation=-p.distance/.46;
   hub.rotation.x=rotation;
  }
  rider.lean.visible=!f;
  rider.rear.color.set(p.speed<1.04||p.damage>0?'#ff483e':darkness>.39?'#f45c4f':'#c2605b');
  rider.front.color.set(darkness>.36?'#fff0aa':'#ecd8a9');
  const forwardX=Math.sin(p.heading),forwardZ=Math.cos(p.heading);
  rider.groundLight.position.set(p.x+forwardX,p.y+1.86,p.z+forwardZ);
  rider.groundLight.target.position.set(p.x+forwardX*17,p.y-.14,p.z+forwardZ*17);
  rider.groundLight.intensity=(darkness>.42||inTunnel)?72+darkness*92:0;
  renderCars(vehicles,run.traffic,darkness);
  for(let i=0;i<world.lights.poles.length;i++){
   const light=world.lights.poles[i],active=signalPhase(light.signal,t).color===light.status;
   stamp(world.lights.lamps,i,light.x,light.y,light.z,.43,.36,.26,light.heading,0,0,active?bloomColors[light.status]:'#3a4b42');
  }
  world.lights.lamps.instanceMatrix.needsUpdate=true;world.lights.lamps.instanceColor.needsUpdate=true;
  const compact=innerWidth/innerHeight<.85;
  const back=playing?(inTunnel?6.35:compact?8.6:10.75):(compact?9.4:13.3);
  const drift=f?0:playing?-.34:-2.4;
  const h=f?2.65:playing?(inTunnel?4.26:compact?4.72:5.25):(compact?5.8:6.6);
  if(!playing){
    desired.set(267,91,-570);
    target.set(25,32,-370);
  }else if(f){
    desired.set(p.x+forwardX*.68,p.y+h+.07*Math.sin(p.distance*5),p.z+forwardZ*.68);
    target.set(p.x+forwardX*29,p.y+2.75+pitch*4.1,p.z+forwardZ*29);
  }else{
    desired.set(p.x-forwardX*back+forwardZ*drift,p.y+h,p.z-forwardZ*back-forwardX*drift);
    const sight=playing?13.2:22;
    target.set(p.x+forwardX*sight,p.y+(playing?2.55:5.29)+pitch*1.55,p.z+forwardZ*sight);
  }
  const lerp=ready?1-Math.exp(-delta*(f?14:playing?7.1:3.9)):1;
  camera.position.lerp(desired,lerp);
  look.lerp(target,lerp);
  camera.lookAt(look);
  skybox.mesh.position.copy(camera.position);
  ready=true;
  renderer.render(scene,camera);
  geometryState.drawCalls=renderer.info.render.calls;
  geometryState.triangles=renderer.info.render.triangles;
 }
 return {draw,resize,hardware,levels,quality:()=>({index:level,label:levels[level].name,scale,renderWidth:canvas.width,renderHeight:canvas.height,...geometryState}),snap:()=>{ready=false;}};
}
