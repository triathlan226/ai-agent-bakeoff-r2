import * as T from 'three';
import {at,bridge,checkpoints,clamp,closest,coastline,heightAt,inLake,length,mix,signals,spanHas,stations,tunnel} from './route.mjs';
import {addFace,Batch,geos,indexedSurface,seeded,sign,span,stamp,transformPoint} from './geometry.mjs';
import {makeLandmarks,tree} from './landmarks.mjs';

const tones=['#73986e','#739b72','#6f976e','#83a278','#7fa079','#8aa57e'];
const grass=new T.Color('#789a73'),forest=new T.Color('#527e66'),topColor=new T.Color('#8b9e8d'),beach=new T.Color('#d0bb97');
const shoreOrigin={x:13,z:-9};
function landscape(scene,rand){
 const verts=[],colors=[];
 const bands=57;
 const grids=[];
 for(let j=0;j<=bands;j++){
  const progress=j/bands;
  grids.push(coastline.map((a,i)=>{
   const p=progress<.002?.002:progress;
   const jiggle=j!==0&&j!==bands?(rand()-.5)*.84:0;
   const x=shoreOrigin.x+(a.x-shoreOrigin.x)*p+jiggle;
   const z=shoreOrigin.z+(a.z-shoreOrigin.z)*p+jiggle;
   const h=heightAt(x,z);
   const shore=clamp((1-progress)*27,0,1);
   return {x,z,y:mix(-.15,h,shore),progress,shore,i};
  }));
 }
 const color=new T.Color();
 for(let j=0;j<grids.length-1;j++){
  for(let i=0;i<coastline.length;i++){
   const n=(i+1)%coastline.length;
   const a=grids[j][i], b=grids[j][n], c=grids[j+1][i], d=grids[j+1][n];
   const h=(a.y+b.y+c.y+d.y)*.25;
   color.copy(grass).lerp(forest,clamp((h-16)/57,0,1)*.86).lerp(topColor,clamp((h-60)/39,0,1)*.72);
   color.lerp(beach,clamp(1-(bands-j)/4.6,0,.82));
   color.multiplyScalar(.91+rand()*.15);
   addFace(verts,colors,a,b,c,color);
   color.multiplyScalar(.92+rand()*.14);
   addFace(verts,colors,b,c,d,color);
  }
 }
 indexedSurface(scene,verts,colors,new T.MeshLambertMaterial({vertexColors:true,flatShading:true}));
 const banks=[],bankColors=[];
 for(let j=0;j<4;j++){
  for(let i=0;i<coastline.length;i++){
   const n=(i+1)%coastline.length;
   const point=(p,k)=>({x:shoreOrigin.x+(p.x-shoreOrigin.x)*(1+k*.019),y:.042+k*.007,z:shoreOrigin.z+(p.z-shoreOrigin.z)*(1+k*.019)});
   const a=point(coastline[i],j),b=point(coastline[n],j),c=point(coastline[i],j+1),d=point(coastline[n],j+1);
   const c1=new T.Color(['#a6d3be','#78b6ad','#67abaf','#579daa'][j]);
   c1.multiplyScalar(.925+rand()*.12);
   addFace(banks,bankColors,a,b,c,c1);addFace(banks,bankColors,b,c,d,c1);
  }
 }
 indexedSurface(scene,banks,bankColors,new T.MeshLambertMaterial({vertexColors:true}));
 const oceanUniforms={sea:{value:new T.Color('#568fa0')},horizon:{value:new T.Color('#bdd9c8')},time:{value:0},clarity:{value:.003}};
 const water=new T.Mesh(new T.PlaneGeometry(12000,12000),new T.ShaderMaterial({
  uniforms:oceanUniforms,depthWrite:true,
  vertexShader:'varying vec3 wp; void main(){ wp=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }',
  fragmentShader:'uniform vec3 sea,horizon;uniform float time,clarity;varying vec3 wp;void main(){vec2 q=wp.xz; float wave=pow(max(0.,sin(q.y*.105+sin(q.x*.043+time*.15)*.56-time*.53)),26.);wave*=smoothstep(.13,.82,sin(q.x*.093+q.y*.027)*.5+.5);float dist=distance(cameraPosition,wp);vec3 c=sea+vec3(.102,.147,.14)*wave*(1.-smoothstep(160.,550.,dist));c=mix(c,horizon,1.-exp(-dist*clarity));gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}'
 }));
 water.rotation.x=-Math.PI/2;water.position.y=.02;scene.add(water);
 return oceanUniforms;
}

function roadRibbon(scene){
 const verts=[],colors=[],stripeVerts=[],stripeColors=[];
 const tar=new T.Color('#4e5858'),shoulder=new T.Color('#918d7c');
 const chalk=new T.Color('#e6dec2'),gold=new T.Color('#efc578');
 const random=seeded(8421);
 const quad=(list,cArray,p,w,v,d,y,c)=>{
   const a=at(p,w),b=at(p,v),e=at(d,w),f=at(d,v);
   for(const k of [a,b,e,f])k.y+=y;
   addFace(list,cArray,a,b,e,c);addFace(list,cArray,e,b,f,c);
 };
 for(let d=0;d<length;d+=2.35){
  const end=Math.min(length,d+2.35);
  const c=tar.clone().multiplyScalar(.955+random()*.079);
  quad(verts,colors,d,-6.48,6.48,end,.105,c);
  quad(verts,colors,d,-8.5,-6.45,end,.080,shoulder);
  quad(verts,colors,d,6.45,8.50,end,.080,shoulder);
  quad(stripeVerts,stripeColors,d,-6.16,-5.97,end,.13,chalk);
  quad(stripeVerts,stripeColors,d,5.97,6.16,end,.13,chalk);
  if(!signals.some(signal=>Math.abs(signal.s-d)<4.6)){
   quad(stripeVerts,stripeColors,d,-8.65,-8.45,end,.16,chalk);
   quad(stripeVerts,stripeColors,d,8.45,8.65,end,.16,chalk);
  }
 }
 for(let d=0;d<length;d+=9){
  const end=Math.min(d+3.65,length);
  quad(stripeVerts,stripeColors,d,-.12,.12,end,.137,gold);
 }
 for(let i=0;i<14;i++){
  const x=-6.2+i*.895;
  for(let j=0;j<2;j++)quad(stripeVerts,stripeColors,j*.77-.67,x,x+.80,j*.77+.036,.165,(i+j)%2===0?chalk:new T.Color('#283e3d'));
 }
 for(const signal of signals){
  for(const dir of [-1,1]){
   const base=signal.s-2.7*dir;
   const lo=dir===1?.20:-6.06, high=dir===1?6.06:-.20;
   quad(stripeVerts,stripeColors,base-.20,lo,high,base+.20,.15,chalk);
   const cross=signal.s+dir*.25;
   for(let x=lo+.15;x<high-.25;x+=.92)quad(stripeVerts,stripeColors,cross-.68,x,x+.46,cross+.76,.15,chalk);
  }
 }
 const material=new T.MeshLambertMaterial({vertexColors:true});
 indexedSurface(scene,verts,colors,material);
 indexedSurface(scene,stripeVerts,stripeColors,material);
}

function inIsland(x,z){
 let inside=false;
 for(let i=0,j=coastline.length-1;i<coastline.length;j=i++){
  const a=coastline[i],b=coastline[j];
  if((a.z>z)!==(b.z>z)&&x<(b.x-a.x)*(z-a.z)/(b.z-a.z)+a.x)inside=!inside;
 }
 return inside;
}
function sideObjects(batch,rand){
 for(let i=0;i<390;i++){
  const s=i*length/390, axis=at(s);
  if(spanHas(bridge,s)||spanHas(tunnel,s)||signals.some(o=>Math.abs(o.s-s)<12))continue;
  for(const d of [-1,1]){
   if(i%3===0){
    const o=at(s,d*8.05);
    batch.add('box',o.x,axis.y+.63,o.z,.18,1.14,.22,'#d0cabc',o.heading);
    batch.add('lamp',o.x,axis.y+1.19,o.z,.21,.19,.24,d===1?'#f5bb74':'#e6edda',o.heading);
   }
   if(i%10===0||i%10===3||i%10===6){
    const o=at(s,d*8.1),q=at(s+5.0,d*8.1);
    span(batch,'box',{...o,y:o.y+.75},{...q,y:q.y+.75},.28,.245,'#a2a797');
   }
  }
  if(i%5===0){
   const o=at(s,(i%2===0?1:-1)*9.25);
   const side=i%2===0?1:-1;
   const top={x:o.x,z:o.z,y:o.y+6.3};
   const over=at(s,side*6.2);
   batch.add('pole',o.x,o.y+3.02,o.z,.243,6.44,.243,'#536769');
   span(batch,'box',top,{x:over.x,z:over.z,y:o.y+6.76},.19,.19,'#617278');
   batch.add('lamp',over.x,o.y+6.65,over.z,.65,.16,1.39,'#f2d995',o.heading);
  }
 }
 for(let i=0;i<560;i++){
  let d=(rand()<.51?-1:1)*(13+rand()**2*95),s=rand()*length;
  if(spanHas(bridge,s)||spanHas(tunnel,s)||signals.some(o=>Math.abs(o.s-s)<18&&Math.abs(d)<28))continue;
  if((s<163||s>length-93)&&Math.abs(d)<29)continue;
  if(checkpoints.some(c=>Math.abs(c.s-s)<29)&&Math.abs(d)<34)continue;
  const p=at(s,d);
  if(inLake(p.x,p.z,1.08)||!inIsland(p.x,p.z))continue;
  const y=heightAt(p.x,p.z);
  if(y<2.5)continue;
  const type=(p.z>325)?2:(y>26?1:0);
  tree(batch,p.x,y-.2,p.z,2.0+rand()*5.5,type);
 }
 for(let j=0;j<187;j++){
  const x=-200+rand()*447,z=-460+rand()*925;
  if(!inIsland(x,z)||inLake(x,z,1.10))continue;
  const road=closest(x,z);
  if(road.dist<18)continue;
  const y=heightAt(x,z,road);
  if(y>30)tree(batch,x,y-.3,z,2.2+rand()*5.2,1);
 }
}
function buildings(batch,scene,rand){
 function house(p,w,d,h,tall,style){
  const turf=heightAt(p.x,p.z);
  const y=turf-.5;
  const facing=p.heading+(p.side>0?Math.PI/2:-Math.PI/2);
  const base={...p,y};
  const finish=(kind,x,z,up,sx,sy,sz,color,angle=0)=>{
   const o=transformPoint(base,facing,x,z,up);
   batch.add(kind,o.x,o.y,o.z,sx,sy,sz,color,facing+angle);
  };
  const tint=['#c4a890','#99ac9d','#cebea0','#b2c2af','#c9a58e','#a0b9b4'][style%6];
  finish('box',0,0,h*.5,w,h,d,tint);
  finish('box',0,0,.43,w+1.8,.79,d+1.5,'#b9a78e');
  if(tall){
    finish('box',0,0,h+.35,w+.44,.52,d+.40,'#e0cdb0');
    finish('pole',w*.25,-d*.29,h+1.12,1.24,1.57,1.24,'#779091');
  }else{
    finish('roof',0,0,h+.45,w+.8,2.14,d+.74,style%2?'#8f6556':'#a46d57');
  }
  for(let j=0;j<Math.min(7,Math.floor((h-1.9)/2.5));j++){
   const y=2.5+j*2.46;
   for(let i=0;i<Math.floor(w/1.82);i++){
    const x=-w*.5+1.01+1.79*i;
    if(j===0&&(i===0||i===Math.floor(w/1.82)-1))continue;
    finish('window',x,d*.5+.025,y,.96,.96,.10,(i+j+style)%4===0?'#e4c291':'#66847e');
   }
   if(tall)for(let i=0;i<Math.floor(d/2.55);i++){
    const z=-d*.5+1.28+i*2.34;
    finish('window',w*.5+.03,z,y,.13,.78,.96,(i+j+style)%3===0?'#d7c58f':'#6b8881');
   }
  }
  if(!tall||h<20){
   finish('box',0,d*.5+.17,1.2,w*.39,2.03,.19,'#506b63');
   finish('box',0,d*.5+1.01,2.45,w*.82,.17,1.84,style%3===0?'#799286':style%3===1?'#b87560':'#d1a361',0);
   for(const pattern of [-.31,.04,.33])finish('box',w*pattern,d*.5+1.01,2.51,w*.10,.068,1.84,'#e4d5aa');
  }
  return {base,facing};
 }
 const towns=[[0,178,true],[281,344,false],[401,450,false],[541,594,false],
  [679,712,false],[780,830,false],[910,965,false],[1040,1077,false],[1140,1180,false],
  [1270,1327,false],[1420,1465,false],[1560,1600,false],[1887,1917,false],[2000,2053,false],[2124,2166,false],[2190,length,true]];
 for(const [from,to,tall] of towns){
  for(let s=from;s<to;s+=tall?12.4:12.0){
   if(signals.some(a=>Math.abs(s-a.s)<9)||checkpoints.some(a=>Math.abs(s-a.s)<19)||stations.some(a=>Math.abs(s-a.s)<16))continue;
   for(const side of [-1,1]){
    const d=side*(tall?14.6+rand()*4.8:14.3+rand()*5.1);
    const p=at(s+rand()*3.5,d);
    if(!inIsland(p.x,p.z)||inLake(p.x,p.z,1.12))continue;
    const style=Math.floor(rand()*6);
    house({...p,side},tall?7.4+rand()*5.1:6.9+rand()*3.3,6.0+rand()*4.1,tall?6+rand()*20:3.4+rand()*5,tall,style);
    if(tall&&rand()<.87){
     const q=at(s+rand()*5.2,side*(30+rand()*9));
     if(inIsland(q.x,q.z))house({...q,side},9+rand()*7,9+rand()*8,12+rand()*35,true,style+1);
    }
   }
  }
 }
 const custom=[
  [24,1,'晨光茶行','手沖・冷泡','#3b7774'],[40,-1,'島風旅店','環島旅行','#a26f52'],
  [139,1,'山路食堂','便當・熱湯','#9a5b49'],[570,-1,'湖邊小舖','紅茶・茶葉蛋','#5b7964'],
  [802,1,'山間郵局','寄出環島明信片','#587963'],[1168,-1,'南灣冰室','枝仔冰・冰茶','#5c7f86'],
  [1996,1,'東岸商店','補給・休息','#777953']
 ];
 for(const [s,side,name,sub,bg] of custom){
  const p=at(s,side*13.2);
  if(!inIsland(p.x,p.z))continue;
  const y=heightAt(p.x,p.z);
  sign(scene,{x:p.x,z:p.z,y:y+3.3},p.heading+(side>0?Math.PI*.66:Math.PI*1.34),[name,sub],{w:6.1,h:2.7,bg});
 }
 for(let row=0;row<5;row++){
  const s=231+row*37;
  for(const side of [-1,1]){
   const point=at(s,side*30);
   if(!inIsland(point.x,point.z))continue;
   for(let k=-2;k<=2;k++){
    const o=transformPoint({...point,y:heightAt(point.x,point.z)},point.heading,k*2,0,-.78);
    batch.add('box',o.x,o.y,o.z,1.57,.38,20,tones[(row+8+k)%tones.length],point.heading+.03);
   }
  }
 }
}
function makeBridge(batch,scene){
 const orange='#c78364',iron='#aeb6a0';
 for(let s=bridge.start;s<bridge.end;s+=3.3){
  const end=Math.min(bridge.end,s+3.3);
  for(const side of [-1,1]){
   const a=at(s,side*7.95),b=at(end,side*7.95);
   span(batch,'box',{...a,y:a.y+1.75},{...b,y:b.y+1.75},.51,.43,orange);
   span(batch,'box',{...a,y:a.y+.44},{...b,y:b.y+.44},.31,.30,iron);
   batch.add('box',a.x,a.y+.94,a.z,.33,1.46,.35,iron,a.heading);
   const rise=(x)=>2.1+Math.sin(Math.PI*(x-bridge.start)/(bridge.end-bridge.start))*8.1;
   const pa={...a,y:a.y+rise(s)},pb={...b,y:b.y+rise(end)};
   span(batch,'box',pa,pb,.46,.47,orange);
   if(s%5<3.7)span(batch,'box',{...a,y:a.y+1.77},pa,.19,.21,iron);
  }
 }
 for(let i=1;i<=3;i++){
  const a=at(mix(bridge.start,bridge.end,i/4));
  batch.add('box',a.x,a.y*.46,a.z,5.8,a.y*.96,3.0,'#a5a48f',a.heading);
 }
 const start=at(bridge.start-11,9.8);
 sign(scene,{...start,y:start.y+3.55},start.heading+Math.PI,['雙潭橋','日月潭風景區'],{w:7.0,h:2.8,bg:'#678f7c'});
}
function makeTunnel(batch,scene){
 const shell=[],grey='#777f79';
 function arch(s,i,r=1){
   const rad=i/16*Math.PI;
   const p=at(s,Math.cos(rad)*8.7*r);
   return {...p,y:p.y+Math.sin(rad)*7.6*r+.12};
 }
 for(let s=tunnel.start;s<tunnel.end;s+=1.68){
  const end=Math.min(tunnel.end,s+1.68);
  for(let j=0;j<16;j++){
   const a=arch(s,j),b=arch(end,j),c=arch(s,j+1),d=arch(end,j+1);
   for(const p of [a,c,b,b,c,d])shell.push(p.x,p.y,p.z);
  }
 }
 indexedSurface(scene,shell,null,new T.MeshLambertMaterial({color:'#68746e',side:T.DoubleSide,flatShading:true}));
 for(const s of [tunnel.start,tunnel.end]){
  for(let i=0;i<16;i++)span(batch,'box',arch(s,i,1.05),arch(s,i+1,1.05),.82,.63,i%2?'#9c9f90':grey);
  for(const d of [-1,1]){
   const a=at(s,d*9.41);
   batch.add('box',a.x,a.y+1.73,a.z,.85,3.25,1.10,'#b6ad92',a.heading);
   const b=at(s,d*12.3);
   batch.add('rock',b.x,b.y+2.0,b.z,7.1,11.8,13.0,'#8a9588',a.heading);
  }
 }
 for(let s=tunnel.start+4;s<tunnel.end-2;s+=5.2){
   const p=at(s,-1.6);
   batch.add('roofLight',p.x,p.y+6.86,p.z,1.55,.17,.53,'#ffe9b0',p.heading);
 }
 const entry=at(tunnel.start-14,9.8);
 sign(scene,{...entry,y:entry.y+3.50},entry.heading+Math.PI,['東岸隧道','開啟車燈・減速慢行'],{w:8.3,h:3.25,bg:'#466c7c'});
}
function makeStations(batch,scene){
 for(const s of stations){
  const p=at(s,14.6),y=heightAt(p.x,p.z);
  const base={...p,y};
  const place=(kind,x,z,h,w,d,c,offset)=>{
   const q=transformPoint(base,p.heading,x,z,offset);
   batch.add(kind,q.x,q.y,q.z,w,h,d,c,p.heading);
  };
  place('box',0,0,.27,13.5,21.4,'#bcb6a0',.15);
  for(const z of [-6,6]){
   place('box',0,z,4.6,.43,.46,'#d8d1ae',2.28);
   place('box',1.2,z,2.22,1.42,1.02,'#de9e63',1.12);
   place('window',.49,z,1.15,.10,.77,'#83b3a5',1.33);
  }
  place('box',0,0,.57,9.0,17.9,'#548374',4.57);
  place('roofLight',.60,0,.12,2.03,15.33,'#e8dbb1',4.23);
  const approach=at(s-10,9.6);
  batch.add('pole',approach.x,approach.y+2,approach.z,.28,4.25,.28,'#e2cda7');
  sign(scene,{...approach,y:approach.y+4.23},approach.heading+Math.PI,[s.name,'停車　按 F 加油'],{w:7.45,h:3.03,bg:'#9d633f'});
 }
}
function intersections(batch,scene){
 const visible=[];
 const pavement=[],paint=[],asphalt=new T.Color('#576160'),trim=new T.Color('#d3c7b1');
 for(const signal of signals){
  const center=at(signal.s);
  for(const side of [-1,1]){
   const position=(s,d)=>{
    const sample=at(signal.s+s,side*d),local=heightAt(sample.x,sample.z);
    return {...sample,y:Math.max(sample.y-.18,local)+.15};
   };
   for(let d=6.35;d<28;d+=2.1){
    const a=position(-3.25,d),b=position(3.25,d),c=position(-3.25,d+2.1),e=position(3.25,d+2.1);
    addFace(pavement,paint,a,b,c,asphalt);addFace(pavement,paint,c,b,e,asphalt);
    for(const u of [-3.19,2.98]){
     const e=position(u,d),f=position(u+.20,d),g=position(u,d+2.1),h=position(u+.20,d+2.1);
     for(const p of [e,f,g,h])p.y+=.04;
     addFace(pavement,paint,e,f,g,trim);addFace(pavement,paint,g,f,h,trim);
    }
   }
   const p=at(signal.s,side*8.47);
   const target=at(signal.s,side*3.05);
   const y=p.y;
   batch.add('pole',p.x,y+2.8,p.z,.32,5.74,.32,'#5c6f6f');
   span(batch,'box',{...p,y:y+5.55},{...target,y:y+5.55},.23,.23,'#687878');
   batch.add('box',target.x,y+5.14,target.z,1.03,1.74,.64,'#283c3c',center.heading);
   const facing=center.heading+(side===1?Math.PI:0);
   const anchor=transformPoint({...target,y:y+5.1},facing,0,.37);
   visible.push({signal,anchor,heading:facing});
  }
  const booth=at(signal.s+8,10.16);
  batch.add('box',booth.x,booth.y+1.55,booth.z,3.21,3.16,2.97,'#c8b295',center.heading);
  batch.add('roof',booth.x,booth.y+3.48,booth.z,3.95,1.25,3.5,'#7e8d78',center.heading);
 }
 indexedSurface(scene,pavement,paint,new T.MeshLambertMaterial({vertexColors:true}));
 const mat=new T.MeshBasicMaterial({color:'#ffffff'});
 const lamps=new T.InstancedMesh(geos.orb,mat,visible.length*3);
 lamps.frustumCulled=false;scene.add(lamps);
 const poles=visible.flatMap(({signal,anchor,heading})=>[
    {signal,x:anchor.x,y:anchor.y+.54,z:anchor.z,heading,status:'red'},
    {signal,x:anchor.x,y:anchor.y+.02,z:anchor.z,heading,status:'amber'},
    {signal,x:anchor.x,y:anchor.y-.5,z:anchor.z,heading,status:'green'}
 ]);
 return {poles,lamps};
}
function startGate(batch,scene){
 const a=at(3,-8.6),b=at(3,8.6),p=at(3);
 for(const q of [a,b])batch.add('box',q.x,q.y+2.85,q.z,.68,5.62,.65,'#487977',q.heading);
 span(batch,'box',{...a,y:a.y+5.52},{...b,y:b.y+5.52},.57,.74,'#54867a');
 const d={...p,x:p.x-p.tx*.42,z:p.z-p.tz*.42,y:p.y+5.46};
 sign(scene,d,p.heading+Math.PI,['福爾摩沙環島線'],{w:9.25,h:1.55,bg:'#37736b',emphasis:58});
}
export function buildWorld(scene){
 const rand=seeded(170531), batch=new Batch();
 const sea=landscape(scene,rand);
 roadRibbon(scene);
 buildings(batch,scene,rand);
 sideObjects(batch,rand);
 makeLandmarks(batch,scene,rand);
 makeBridge(batch,scene);
 makeTunnel(batch,scene);
 makeStations(batch,scene);
 startGate(batch,scene);
 const lights=intersections(batch,scene);
 batch.flush(scene);
 return {batch,sea,lights};
}
