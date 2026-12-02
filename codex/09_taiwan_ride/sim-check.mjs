import assert from 'node:assert/strict';
import {angleDiff,at,checkpoints,forwardDistance,length,signalPhase,signals,stations} from './src/route.mjs';
import {autoInputs,lane,newRun,simulate,stepSeconds,trafficStats} from './src/sim.mjs';

const control = (opts={}) => ({gas:0,brake:0,steer:0,horn:false,service:false,...opts});
function ride(position,init={}){
 const run=newRun();
 run.traffic=[];
 const d=init.d??lane;
 const p=at(position,d);
 const heading=p.heading+(init.yaw??0);
 const speed=init.speed??0;
 Object.assign(run.player,{x:p.x,y:p.y,z:p.z,d,s:p.s,index:p.index,heading,speed,
  vx:Math.sin(heading)*speed,vz:Math.cos(heading)*speed,fuel:init.fuel??74});
 return run;
}

const demo=newRun(), pilot={};
let minimum=Infinity,redCrossings=0,queuedFrames=0;
const collected=[];
for(let i=0;i<240/stepSeconds&&!demo.completed;i++){
 const previous=demo.traffic.map(car=>car.s);
 simulate(demo,autoInputs(demo,pilot));
 const traffic=trafficStats(demo);
 minimum=Math.min(minimum,traffic.minimumGap);
 if(traffic.redQueue)queuedFrames++;
 for(const [k,car] of demo.traffic.entries()){
  const moved=forwardDistance(previous[k],car.s,car.dir);
  for(const signal of signals){
   const gap=forwardDistance(previous[k],signal.s,car.dir);
   if(gap>1e-6&&gap<=moved&&signalPhase(signal,demo.time).color==='red')redCrossings++;
  }
 }
 for(const event of demo.markers)if(event.kind==='checkpoint')collected.push(event.name);
 demo.markers.length=0;
}
assert(demo.result?.finished);
assert.deepEqual(collected,checkpoints.map(x=>x.name));
assert.equal(demo.pumpCount,1);
assert.equal(demo.collisions,0);
assert.equal(demo.redLights,0);
assert.equal(redCrossings,0);
assert(minimum>=6.3-1e-6);
assert(queuedFrames>0);

const light=signals[0];
const jumper=ride(light.s-.45,{speed:17});
for(let i=0;i<8;i++)simulate(jumper,control({gas:.70}));
assert.equal(jumper.redLights,1);
assert(jumper.markers.some(e=>e.kind==='violation'&&e.text.includes(light.name)));

const secondPoint=ride(checkpoints[1].s-.30,{speed:15});
for(let i=0;i<12;i++)simulate(secondPoint,control({gas:.7}));
assert.equal(secondPoint.next,0);
const firstPoint=ride(checkpoints[0].s-.30,{speed:15});
for(let i=0;i<12;i++)simulate(firstPoint,control({gas:.7}));
assert.equal(firstPoint.next,1);

const clear=ride(245,{speed:22}),wet=ride(245,{speed:22});
wet.weather='rain';
for(let i=0;i<45;i++){
 simulate(clear,control({brake:1}));
 simulate(wet,control({brake:1}));
}
assert(wet.player.speed>clear.player.speed+1.7);
assert(wet.player.fuel<74 && clear.player.fuel<74);
const station=stations[0];
const stopped=ride(station.s-2,{fuel:28});
simulate(stopped,control({service:true}));
assert.equal(stopped.player.fuel,100);
const rolling=ride(station.s-2,{fuel:28,speed:12});
simulate(rolling,control({service:true}));
assert.equal(rolling.pumpCount,0);

const safeRight=ride(20,{speed:10});
const initial=at(20).heading;
for(let i=0;i<16;i++)simulate(safeRight,control({steer:1}));
assert(angleDiff(safeRight.player.heading,initial)<-.015&&safeRight.player.lean>.05);
const bump=ride(41,{speed:10,d:8.36,yaw:-.42});
for(let i=0;i<19;i++)simulate(bump,control({gas:.4}));
assert(bump.collisions>=1&&bump.player.speed<8);
const horn=ride(50);
const car=newRun().traffic[0];
const behind=at(39,lane);
Object.assign(car,{s:behind.s,x:behind.x,z:behind.z,speed:12});
horn.traffic.push(car);
simulate(horn,control());
assert(horn.markers.some(e=>e.kind==='ai-horn'));
console.log(JSON.stringify({routeMeters:length,result:demo.result,checkpoints:collected,
 minimumSpacing:minimum,aiRedCrossings:redCrossings,queuedFrames,wetBrakeSpeed:wet.player.speed,
 dryBrakeSpeed:clear.player.speed,assertions:'全部通過'},null,2));
