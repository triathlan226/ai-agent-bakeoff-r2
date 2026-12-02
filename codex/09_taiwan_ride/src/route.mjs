export const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
export const mix=(a,b,t)=>a+(b-a)*t;
export const approach=(value,target,amount)=>value<target?Math.min(value+amount,target):Math.max(value-amount,target);
export const angleDiff=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b));
export const mod=(x,n)=>((x%n)+n)%n;

const anchors=[
 [119,-443,13],[36,-427,11],[-43,-383,9],[-111,-322,7],[-157,-251,7],[-184,-189,10],
 [-171,-120,12],[-149,-65,16],[-164,-7,19],[-177,56,21],[-161,114,25],[-123,172,28],
 [-142,244,16],[-145,306,9],[-109,367,7],[-56,410,8],[1,452,9],[52,464,12],
 [89,423,14],[101,365,14],[92,304,12],[110,239,14],[139,171,18],[164,103,22],
 [183,41,25],[193,-28,24],[215,-97,20],[220,-168,17],[235,-235,14],[219,-300,13],
 [225,-367,14],[219,-418,16],[184,-452,16],[153,-454,14]
];
const edge=[
 [155,-532],[196,-513],[215,-486],[255,-459],[272,-405],[271,-354],[269,-306],
 [280,-251],[269,-193],[258,-141],[251,-83],[240,-25],[231,32],[204,92],
 [185,151],[164,218],[151,279],[144,349],[131,404],[107,467],[81,515],
 [50,525],[26,501],[4,474],[-66,466],[-120,426],[-161,378],[-195,326],
 [-204,265],[-205,197],[-228,138],[-240,65],[-252,-6],[-255,-81],[-246,-151],
 [-231,-216],[-207,-266],[-180,-312],[-146,-358],[-112,-401],[-63,-441],
 [-6,-477],[56,-496],[104,-508]
];
function cat(a,b,c,d,t){
 return b+(c-a)*t/2+(2*a-5*b+4*c-d)*t*t/2+(-a+3*b-3*c+d)*t*t*t/2;
}
function spline(list,per){
 const out=[];
 for(let k=0;k<list.length;k++){
  const points=[list[mod(k-1,list.length)],list[k],list[(k+1)%list.length],list[(k+2)%list.length]];
  for(let i=0;i<per;i++)out.push(points[1].map((_,j)=>cat(...points.map(p=>p[j]),i/per)));
 }
 return out;
}
export const coastline=spline(edge,3).map(([x,z])=>({x,z}));
const curve=spline(anchors,30);
export const track=[];
export let length=0;
for(let i=0;i<curve.length;i++){
 const [x,z,y]=curve[i];
 const previous=curve[mod(i-1,curve.length)], next=curve[(i+1)%curve.length];
 if(i)length+=Math.hypot(x-previous[0],z-previous[1]);
 const dx=next[0]-previous[0], dz=next[1]-previous[1], norm=Math.hypot(dx,dz);
 track.push({x,z,y,s:length,tx:dx/norm,tz:dz/norm,index:i});
}
length+=Math.hypot(curve[0][0]-curve.at(-1)[0],curve[0][1]-curve.at(-1)[1]);
export function at(distance,off=0){
 const s=mod(distance,length);
 let low=0,high=track.length-1;
 while(low<high){
  const mid=Math.ceil((low+high)/2);
  if(track[mid].s<=s)low=mid;else high=mid-1;
 }
 const a=track[low],b=track[(low+1)%track.length];
 const t=(s-a.s)/((b.s||length)-a.s);
 const tx=mix(a.tx,b.tx,t),tz=mix(a.tz,b.tz,t);
 return {x:mix(a.x,b.x,t)-tz*off,z:mix(a.z,b.z,t)+tx*off,y:mix(a.y,b.y,t),s,tx,tz,heading:Math.atan2(tx,tz),index:low};
}
export function closest(x,z,near=null,radius=29){
 let best=Infinity, result=null;
 const head=near===null?0:near-radius;
 const end=near===null?track.length:near+radius+1;
 for(let i=head;i<end;i++){
  const index=mod(i,track.length),p=track[index],q=track[(index+1)%track.length];
  const ax=q.x-p.x,az=q.z-p.z, norm2=ax*ax+az*az;
  const t=clamp(((x-p.x)*ax+(z-p.z)*az)/norm2,0,1);
  const px=p.x+ax*t,pz=p.z+az*t;
  const dx=x-px,dz=z-pz,dist=dx*dx+dz*dz;
  if(dist>=best)continue;
  best=dist;
  const segment=Math.sqrt(norm2);
  result={x:px,z:pz,y:mix(p.y,q.y,t),s:mod(p.s+segment*t,length),index,dist:Math.sqrt(dist),d:(-az*dx+ax*dz)/segment,heading:Math.atan2(ax,az)};
 }
 return result;
}
const pos=(segment,offset=0)=>track[segment*30].s+offset;
export const checkpoints=[
 {name:'台北 101',short:'101',s:pos(1,3),color:'#7dd8be',description:'信義市街・竹節塔樓'},
 {name:'日月潭',short:'潭',s:pos(6,1),color:'#79d9df',description:'邵族湖畔・雙潭水色'},
 {name:'阿里山',short:'山',s:pos(10,3),color:'#f3a17e',description:'林鐵小站・紅色登山列車'},
 {name:'墾丁燈塔',short:'塔',s:pos(17,0),color:'#ffdb8f',description:'南岬草原・白色鵝鑾鼻塔'},
 {name:'太魯閣',short:'峽',s:pos(27,0),color:'#b4ccf5',description:'東岸山谷・大理石峽與牌樓'}
];
export const signals=[
 {name:'信義路口',s:pos(1,-23),shift:1},
 {name:'湖畔路口',s:pos(6,40),shift:13},
 {name:'南岬路口',s:pos(16,-19),shift:24},
 {name:'峽谷路口',s:pos(27,-27),shift:6}
];
export const stations=[
 {name:'西岸加油站',s:pos(3,-5)},
 {name:'南端加油站',s:pos(15,-13)},
 {name:'東岸加油站',s:pos(23,0)}
];
export const bridge={start:pos(6,-32),end:pos(6,18)};
export const tunnel={start:pos(24,-15),end:pos(24,28)};
export function spanHas(span,s){return s>=span.start&&s<=span.end}
export function forwardDistance(from,to,dir=1){return mod((to-from)*dir,length)}
const mountains=[[-26,-285,90,94,108],[35,-205,120,84,119],[14,-84,139,100,119],[-8,58,120,105,117],[40,156,115,83,92],[19,254,88,77,84],[79,310,46,70,94],[86,-361,60,70,75]];
export const lakes=[{x:-112,z:-129,rx:31,rz:49},{x:-83,z:-144,rx:30,rz:30}];
export function inLake(x,z,factor=1){
 return lakes.some(a=>Math.hypot((x-a.x)/a.rx,(z-a.z)/a.rz)<factor);
}
export function heightAt(x,z,near=null){
 const base=near??closest(x,z);
 let h=5+2*Math.sin(x*.075)+1.5*Math.cos(z*.057);
 let sum=0;
 for(const [mx,mz,amp,sx,sz] of mountains)sum+=amp*Math.exp(-(((x-mx)/sx)**2+((z-mz)/sz)**2));
 h+=sum*.69+(Math.sin(x*.115+z*.03)*Math.cos(z*.10)*7+Math.sin(x*.26-z*.16)*2.7)*clamp(sum/90,0,1);
 const shoulder=clamp((base.dist-11)/37,0,1);
 h=mix(base.y-.33,h,shoulder*shoulder*(3-2*shoulder));
 if(inLake(x,z,.99)&&base.dist>16)h=8.15;
 if(spanHas(bridge,base.s)&&base.dist<25)h=mix(1.2,h,clamp((base.dist-11)/14,0,1));
 if(base.s>=tunnel.start-5&&base.s<=tunnel.end+5){
  const clearance=clamp((base.dist-15.5)/24,0,1);
  h=mix(base.y-1.25,h,clearance*clearance);
  if(base.dist>18&&base.dist<38){
   const depth=Math.sin(Math.PI*(base.s-tunnel.start)/(tunnel.end-tunnel.start));
   h+=Math.max(0,depth)*(38-base.dist)*.59;
  }
 }
 return h;
}
export function signalPhase(signal,time){
 const period=33,phase=mod(time+signal.shift,period);
 return {color:phase<10?'red':phase>=30?'amber':'green',remaining:phase<10?10-phase:phase<30?30-phase:period-phase};
}
