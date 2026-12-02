import {angleDiff,approach,at,checkpoints,clamp,closest,forwardDistance,length,mix,mod,signalPhase,signals,stations} from './route.mjs';

export const stepSeconds=1/90;
export const maxSpeed=33;
export const lane=3.18;
const noInput={gas:0,brake:0,steer:0,service:false,horn:false};
const grip={clear:1,rain:.63,fog:.91};
const flowColors=['#d98b67','#e5c184','#b4d4c7','#6f97aa','#e8e0cd','#b28599','#507682'];
export function newRun(){
 const start=at(0,lane);
 return {
  time:0, daylight:9.7, weather:'clear',
  player:{x:start.x,z:start.z,y:start.y,heading:start.heading,vx:0,vz:0,speed:0,steer:0,slip:0,lean:0,
    s:0,d:lane,index:start.index,fuel:74,distance:0,lapProgress:0,hitCooldown:0,damage:0,hornTimer:0},
  traffic:Array.from({length:28},(_,i)=>{
   const dir=i%2===0?1:-1, row=Math.floor(i/2);
   const offset=dir*lane;
   const s=mod(row*(length/14)+(dir===1?31:63)+(row%3)*12,length);
   const {x,z}=at(s,offset);
   return {id:i,s,dir,speed:12+(row%4)*2.4,cruise:18+(row%5)*1.62,offset,x,z,color:flowColors[i%flowColors.length],hornTimer:0,braking:false,stop:'',moves:0,kind:i%6===0?'van':'car'};
  }),
  next:0, collisions:0, redLights:0, completed:false, result:null,
  markers:[], cooldown:0, pumpCount:0, failed:false,
  totalViolations:{wall:0,vehicle:0}
 };
}

export function evaluate(run){
 if(run.failed)return 'C';
 const penalties=run.redLights*2+run.collisions;
 if(penalties===0&&run.time<200)return 'S';
 if(penalties<4&&run.time<280)return 'A';
 if(penalties<10)return 'B';
 return 'C';
}
function event(run,kind,text,other={}){
 run.markers.push({kind,text,...other});
}

function headingSense(player){
 return Math.cos(angleDiff(player.heading,at(player.s).heading))>=0?1:-1;
}
function stopInDistance(speed,dist,brake){
 return Math.min(speed,Math.sqrt(Math.max(0,2*brake*dist)));
}
function trafficStep(run,dt){
 const p=run.player, cars=run.traffic, steps=[];
 for(const car of cars){
  car.hornTimer=Math.max(0,car.hornTimer-dt);
  car.stop='';
  let pace=car.cruise*(run.weather==='rain'?.87:run.weather==='fog'?.80:1);
  let maxMove=Infinity, nearest=Infinity, front=null;
  for(const peer of cars){
   if(peer.id===car.id||peer.dir!==car.dir)continue;
   const gap=forwardDistance(car.s,peer.s,car.dir);
   if(gap<nearest){nearest=gap;front=peer}
  }
  if(front&&nearest<50){
   const safeGap=6.3+car.speed*.20;
   pace=Math.min(pace,Math.max(0,front.speed+(nearest-safeGap)*.58),stopInDistance(pace,nearest-6.3,6.7)+front.speed*.32);
   maxMove=Math.min(maxMove,Math.max(0,nearest-6.3));
   if(car.speed<1.2&&nearest<11)car.stop='車流';
  }
  for(const signal of signals){
   const ahead=forwardDistance(car.s,signal.s,car.dir);
   const phase=signalPhase(signal,run.time);
   if(ahead>84||phase.color==='green'||(phase.color==='amber'&&ahead<car.speed*.48+3))continue;
   const limit=Math.max(0,ahead-2.65);
   pace=stopInDistance(pace,limit,5.7);
   maxMove=Math.min(maxMove,limit);
   if(ahead<5.7&&car.speed<1.2)car.stop='紅燈';
  }
  const playerGap=forwardDistance(car.s,p.s,car.dir);
  const side=Math.abs(p.d-car.offset);
  let targetOffset=car.dir*lane;
  if(playerGap<28&&side<3.0){
   const cushion=Math.max(0,playerGap-5.5);
   pace=Math.min(pace,Math.max(0,p.speed+(playerGap-9)*.6),stopInDistance(pace,cushion,8.5)+p.speed*.43);
   if(side<2.2)maxMove=Math.min(maxMove,cushion);
   if(playerGap<18){
    if(car.hornTimer<=0&&p.speed+2<car.speed){
     car.hornTimer=3.8;
     if(run.cooldown<=0){
      run.cooldown=2.9;
      event(run,'ai-horn','後方車輛鳴喇叭');
     }
    }
    targetOffset+=car.dir*.67;
   }
  }else if(forwardDistance(p.s,car.s,car.dir)<13&&side<2.6){
   targetOffset+=car.dir*.65;
  }
  const speed=approach(car.speed,pace,dt*(pace<car.speed?10.4:4.0));
  const distance=Math.min(speed*dt,maxMove);
  steps.push({speed:Math.min(speed,distance/dt),distance,offset:approach(car.offset,targetOffset,dt*1.25),braking:pace+.65<car.speed});
 }
 for(let i=0;i<cars.length;i++){
  const car=cars[i],a=steps[i];
  car.speed=a.speed;car.s=mod(car.s+a.distance*car.dir,length);car.offset=a.offset;
  car.braking=a.braking;car.moves+=a.distance;
  const next=at(car.s,car.offset);
  car.x=next.x;car.z=next.z;
 }
}
function collision(run,where,message){
 const p=run.player;
 if(p.hitCooldown<=0){
  run.collisions++;run.totalViolations[where]++;
  p.hitCooldown=.70;
  p.damage=.42;
  event(run,'collision',message);
 }
}
function crossing(previous,current,target){
 const delta=angleDiff((current-previous)/length*2*Math.PI,0)*length/(2*Math.PI);
 const gap=forwardDistance(previous,target,delta>=0?1:-1);
 return (Math.abs(delta)>0.0001&&gap>0.0001&&gap<=Math.abs(delta)+.0001)?delta:0;
}
export function stationNearby(run){
 const p=run.player;
 return stations.find(station=>Math.min(forwardDistance(p.s,station.s),forwardDistance(station.s,p.s))<10.5&&Math.abs(p.d)<8.2);
}

export function simulate(run,input=noInput,dt=stepSeconds){
 if(run.completed)return;
 const p=run.player, prevS=p.s;
 run.time+=dt;run.daylight=mod(run.daylight+dt/16,24);
 run.cooldown=Math.max(0,run.cooldown-dt);
 p.hitCooldown=Math.max(0,p.hitCooldown-dt);p.damage=Math.max(0,p.damage-dt);
 p.hornTimer=Math.max(0,p.hornTimer-dt);
 const traction=grip[run.weather];
 const steer=clamp(input.steer||0,-1,1),gas=clamp(input.gas||0,0,1),brake=clamp(input.brake||0,0,1);
 p.steer=mix(p.steer,steer,1-Math.exp(-dt*9));
 const pull=p.fuel>0?gas*(6.6+2.4*(1-p.speed/maxSpeed)):0;
 p.speed=clamp(p.speed+(pull-.070*p.speed-(gas<.05?.72:0)-brake*(11.2*traction+4))*dt,0,maxSpeed);
 if(p.fuel<=0)p.speed=Math.min(p.speed,4.1);
 const turn=p.steer*(.66+.40*p.speed/maxSpeed)*Math.min(1,p.speed/2.3);
 p.heading-=turn*dt*(.69+.31*traction);
 p.slip=mix(p.slip, p.steer*p.speed/maxSpeed*(1-traction)*.31, 1-Math.exp(-dt*3.5));
 const moveHeading=p.heading+p.slip;
 const blend=1-Math.exp(-dt*(3.3+traction*6.5));
 p.vx=mix(p.vx,Math.sin(moveHeading)*p.speed,blend);
 p.vz=mix(p.vz,Math.cos(moveHeading)*p.speed,blend);
 p.x+=p.vx*dt;p.z+=p.vz*dt;
 let road=closest(p.x,p.z,p.index);
 if(road.dist>30)road=closest(p.x,p.z);
 if(road.dist>8.65){
  const sign=Math.sign(road.d), boundary=at(road.s,sign*8.53);
  p.x=boundary.x;p.z=boundary.z;
  const outwardX=-boundary.tz*sign,outwardZ=boundary.tx*sign;
  const component=Math.max(0,p.vx*outwardX+p.vz*outwardZ);
  p.vx-=1.48*component*outwardX;p.vz-=1.48*component*outwardZ;
  if(component>1.15&&p.hitCooldown<=0){
   p.speed*=.58;
   p.heading+=sign*.21;
   collision(run,'wall','擦撞路邊護欄');
  }
  road=closest(p.x,p.z,road.index);
 }
 trafficStep(run,dt);
 if(p.hitCooldown<=0){
  for(const car of run.traffic){
   const dx=p.x-car.x,dz=p.z-car.z;
   if(Math.abs(dx)>5||Math.abs(dz)>5)continue;
   const axis=at(car.s);
   const across=-axis.tz*dx+axis.tx*dz;
   const along=axis.tx*dx+axis.tz*dz;
   if(Math.abs(along)<(car.kind==='van'?3.3:2.82)&&Math.abs(across)<1.82){
    const side=Math.sign(across)||-car.dir;
    const push=(1.9-Math.abs(across))+.36;
    p.x-=axis.tz*side*push;p.z+=axis.tx*side*push;
    p.speed*=.42;
    p.vx=p.vx*.29-axis.tz*side*3.8;p.vz=p.vz*.29+axis.tx*side*3.8;
    p.heading-=side*.16;
    collision(run,'vehicle','碰撞前方車輛');
    road=closest(p.x,p.z,road.index);
    break;
   }
  }
 }
 p.y=road.y;p.d=road.d;p.s=road.s;p.index=road.index;
 p.lean=mix(p.lean,p.steer*(.11+p.speed/maxSpeed*.47),1-Math.exp(-dt*7));
 const motion=Math.hypot(p.vx,p.vz)*dt;
 p.distance+=motion;p.fuel=Math.max(0,p.fuel-motion*.037);
 p.lapProgress+=angleDiff((p.s-prevS)/length*2*Math.PI,0)*length/(2*Math.PI);
 for(const signal of signals){
  if(crossing(prevS,p.s,signal.s)&&signalPhase(signal,run.time).color==='red'){
   run.redLights++;
   event(run,'violation','闖紅燈 · '+signal.name);
  }
 }
 const station=stationNearby(run);
 if(input.service&&station&&p.speed<2.1&&p.fuel<98){
  p.fuel=100; run.pumpCount++;
  event(run,'service',station.name+' · 已加滿油');
 }
 if(input.horn&&p.hornTimer<=0){p.hornTimer=.65;event(run,'player-horn','')}
 const goal=checkpoints[run.next];
 if(goal&&crossing(prevS,p.s,goal.s)>0){
  run.next++;
  event(run,'checkpoint','已打卡 · '+goal.name,{checkpoint:run.next,name:goal.name});
 }
 if(run.next===checkpoints.length&&p.lapProgress>length-30&&crossing(prevS,p.s,0)>0){
  finish(run,true);
 }
}
export function finish(run,finished){
 run.completed=true;run.failed=!finished;
 run.result={finished,seconds:+run.time.toFixed(3),checkpoints:run.next,collisions:run.collisions,redLights:run.redLights};
 event(run,'result',finished?'環島完成':'尚未完成環島');
}

export function autoInputs(run,controller){
 const p=run.player,brakeGrip=grip[run.weather];
 const look=8+p.speed*.49;
 const goal=at(p.s+look,lane);
 const targetHeading=Math.atan2(goal.x-p.x,goal.z-p.z);
 const steer=clamp(-angleDiff(targetHeading,p.heading)*3.05,-1,1);
 let target=run.weather==='fog'?25:run.weather==='rain'?26:31.6;
 const bend=Math.abs(angleDiff(at(p.s+look+12).heading,at(p.s+4).heading));
 const bendSoon=Math.abs(angleDiff(at(p.s+look+28).heading,at(p.s+look).heading));
 target=Math.min(target,31.6-18*bend-8*bendSoon);
 if(Math.abs(p.d-lane)>2.75)target=Math.min(target,13.5);
 let shouldRefuel=false;
 for(const station of stations){
  if(p.fuel>=50)continue;
  const gap=forwardDistance(p.s,station.s-3);
  if(gap<57){
   controller.pump=station;
   break;
  }
 }
 if(controller.pump){
  const gap=forwardDistance(p.s,controller.pump.s-3);
  const backward=forwardDistance(controller.pump.s,p.s);
  if(p.fuel>=98||backward<30){controller.pump=null}
  else if(gap<65){
   target=stopInDistance(target,Math.max(0,gap),4.2);
   if(gap<6&&p.speed<2.05)shouldRefuel=true;
  }else if(stationNearby(run)===controller.pump){target=0;shouldRefuel=true;}
 }
 for(const signal of signals){
  const gap=forwardDistance(p.s,signal.s);
  const phase=signalPhase(signal,run.time);
  const openFor=phase.color==='green'?phase.remaining+3:phase.color==='amber'?phase.remaining:0;
  const timeToLine=gap/Math.max(3,p.speed);
  if(gap>70||(openFor>timeToLine+1.0)||(phase.color==='green'&&gap>38))continue;
  target=stopInDistance(target,gap-2.05,4.5*brakeGrip);
 }
 for(const car of run.traffic){
  if(car.dir!==1)continue;
  const gap=forwardDistance(p.s,car.s);
  if(gap>55)continue;
  target=Math.min(target,Math.max(0,car.speed+(gap-9.3)*.54),stopInDistance(target,gap-5.5,5*brakeGrip)+car.speed*.37);
 }
 const diff=target-p.speed;
 return {gas:diff>=-.25?clamp((diff+.45)*.32+.26*p.speed/maxSpeed,0,1):0,
  brake:target<.45?1:clamp((-diff-.45)*.37,0,1),steer,service:shouldRefuel,horn:false};
}

export function trafficStats(run){
 let spacing=Infinity;
 for(const a of run.traffic)for(const b of run.traffic){
  if(a.id!==b.id&&a.dir===b.dir)spacing=Math.min(spacing,forwardDistance(a.s,b.s,a.dir));
 }
 return {count:run.traffic.length,clockwise:run.traffic.filter(c=>c.dir===1).length,counterClockwise:run.traffic.filter(c=>c.dir===-1).length,
  minimumGap:spacing,redQueue:run.traffic.filter(c=>c.stop==='紅燈').length,following:run.traffic.filter(c=>c.stop==='車流').length};
}
