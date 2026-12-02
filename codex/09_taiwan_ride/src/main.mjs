import {checkpoints,clamp,mod,tunnel,spanHas} from './route.mjs';
import {newRun,simulate,autoInputs,evaluate,finish,stepSeconds,trafficStats} from './sim.mjs';
import {graphics} from './graphics.mjs';
import {synth} from './audio.mjs';
import {$,makeUI,showResult,timeLabel} from './ui.mjs';

const search=new URLSearchParams(location.search);
const autoEntry=search.get('demo')==='1';
const dataKey='騎遍福爾摩沙・最佳紀錄-v1';
const rank={S:4,A:3,B:2,C:1};
const weather=['clear','rain','fog'];
const keys=new Set(), touch=new Set(), pulses=new Set(), lastPadButtons=[];
let gamepad={steer:0,gas:0,brake:0,service:false,horn:false,connected:false};
let run=newRun(), controller={}, phase='menu', helpFrom='menu', mode='third', auto=false;
let best=null, metrics=null, renderState='載入中', lastInput={gas:0}, lastEvents=[];
const sound=synth();
try {
 const saved=JSON.parse(localStorage.getItem(dataKey)||'null');
 if(saved&&rank[saved.grade]&&Number.isFinite(saved.seconds))best=saved;
}catch{}
function drawBest(){
 $('menu-best').textContent=best?'本機最佳 '+best.grade+' · '+timeLabel(best.seconds)+' · '+best.redLights+' 次違規':'玩完一圈後，這裡會顯示本機最佳紀錄。';
}
function show(which,focus=true){
 phase=which;
 $('start-screen').hidden=which!=='menu';
 $('pause-screen').hidden=which!=='pause';
 $('help-screen').hidden=which!=='help';
 $('results').hidden=which!=='finished';
 $('hud').hidden=which==='menu'||(which==='help'&&helpFrom==='menu');
 if(!focus)return;
 const id={menu:'start',pause:'resume',help:'help-back',finished:'again'}[which];
 if(id)$(id).focus({preventScroll:true});
 else if(document.activeElement instanceof HTMLElement)document.activeElement.blur();
}
let view;
try{
 view=graphics($('game'),$('rain'));
 renderState='可遊玩';
}catch(e){
 console.error(e);renderState='啟動失敗';
 $('error-text').textContent='無法建立 3D 畫面。請開啟瀏覽器硬體加速，並確認支援 WebGL2。';
 $('start-screen').hidden=true;$('error-panel').hidden=false;
 window.__ride={ready:false,error:e.message};
 throw e;
}
const ui=makeUI();
const fpsHud=$('fps');
const qualityHistory=[];
let oldQuality='';
function recordQuality(ts){
 const q=view.quality(), signature=q.index+'/'+q.renderWidth+'/'+q.renderHeight;
 if(signature===oldQuality)return;
 oldQuality=signature;qualityHistory.push({timeMs:Math.round(ts),...q});
}
function soundView(enabled){
 $('sound').setAttribute('aria-pressed',String(enabled));
 $('sound').setAttribute('aria-label',enabled?'關閉聲音':'開啟聲音');
 $('sound-path').setAttribute('d',enabled?'M17 9q5 3 0 6m1-9q8 6 0 12':'m17 10 4 4m0-4-4 4');
}
function clearInput(){
 keys.clear();touch.clear();pulses.clear();
 document.querySelectorAll('button.active[data-touch]').forEach(button=>button.classList.remove('active'));
}
function start(demonstration,gesture=false){
 run=newRun();controller={};auto=demonstration;mode='third';lastEvents=[];clearInput();
 delete window.__result;
 ui.reset();view.snap();
 if(gesture&&!auto)soundView(sound.set(true));
 show('play');
}
function home(){
 clearInput();mode='third';run=newRun();auto=false;ui.reset();drawBest();view.snap();show('menu');
}
function saveBest(){
 const rating=evaluate(run);
 const d=run.result;
 const penalties=d.collisions+d.redLights*2;
 const prior=best?best.collisions+best.redLights*2:Infinity;
 const record=d.finished&&(!best||rank[rating]>rank[best.grade]||(rating===best.grade&&(penalties<prior||(penalties===prior&&d.seconds<best.seconds))));
 if(record){
  best={...d,grade:rating};
  try{localStorage.setItem(dataKey,JSON.stringify(best))}catch{}
 }
 if(auto)window.__result={...d};
 showResult(run,rating,best,record,auto);
 show('finished');
}
function act(action){
 if(action==='pause'){
  if(phase==='play'){clearInput();show('pause');}
  else if(phase==='pause'){clearInput();show('play');}
  else if(phase==='help')show(helpFrom);
  return;
 }
 if(action==='fps'){
  fpsHud.hidden=!fpsHud.hidden;
  $('pause-fps').textContent=fpsHud.hidden?'顯示 FPS':'隱藏 FPS';
  return;
 }
 if(phase!=='play'&&phase!=='pause')return;
 if(action==='camera'){
  mode=mode==='third'?'first':'third';view.snap();ui.status(mode==='first'?'第一人稱視角':'第三人稱視角');
 }else if(action==='time'){
  run.daylight=mod(run.daylight+4,24);ui.status('已快轉四小時');
 }else if(action==='weather'){
  run.weather=weather[(weather.indexOf(run.weather)+1)%weather.length];
  ui.status({clear:'晴天 · 視線清楚',rain:'雨天 · 注意濕滑路面',fog:'起霧 · 請放慢速度'}[run.weather]);
 }else if(action==='map'){
  $('map-toggle').classList.toggle('large');
  const expanded=$('map-toggle').classList.contains('large');
  $('map-toggle').setAttribute('aria-pressed',String(expanded));
  $('map-toggle').setAttribute('aria-label',expanded?'縮小環島地圖':'放大環島小地圖');
 }
}
const actionKeys={Escape:'pause',KeyP:'pause',KeyC:'camera',KeyT:'time',KeyY:'weather',KeyK:'fps',KeyM:'map'};
const inputKeys=new Set(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','KeyW','KeyA','KeyD','KeyS','Space','KeyF','KeyH']);
addEventListener('keydown',e=>{
 const action=actionKeys[e.code];
 if(action){
  e.preventDefault();
  if(!e.repeat)act(action);
 }
 if(!inputKeys.has(e.code)||phase!=='play')return;
 e.preventDefault();keys.add(e.code);
 if(!e.repeat){
  if(e.code==='KeyF')pulses.add('service');
  if(e.code==='KeyH')pulses.add('horn');
 }
});
addEventListener('keyup',e=>keys.delete(e.code));
addEventListener('blur',clearInput);
for(const b of document.querySelectorAll('[data-touch]')){
 b.addEventListener('pointerdown',e=>{
  e.preventDefault();
  const k=b.dataset.touch;touch.add(k);if(k==='service')pulses.add(k);
  b.setPointerCapture(e.pointerId);b.classList.add('active');
 });
 for(const e of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(e,()=>{
  touch.delete(b.dataset.touch);b.classList.remove('active');
 });
}
function readGamepad(){
 let pad=null;
 try{pad=[...(navigator.getGamepads?.()??[])].find(p=>p?.connected);}catch{}
 if(!pad){
  lastPadButtons.length=0;
  gamepad={steer:0,gas:0,brake:0,service:false,horn:false,connected:false};return;
 }
 const btn=i=>pad.buttons[i]?.value??0;
 const down=i=>btn(i)>.55;
 const pressed=i=>down(i)&&!lastPadButtons[i];
 const a=pad.axes[0]??0;
 const steer=Math.abs(a)<.16?0:Math.sign(a)*(Math.abs(a)-.16)/.84;
 if(phase==='menu'&&pressed(0))start(false);
 else if(phase==='finished'){
  if(pressed(0))start(auto);
  else if(pressed(1))home();
 }else if((phase==='pause'||phase==='help')&&pressed(1))act('pause');
 else if(phase==='pause'){
  for(const [i,action] of [[12,'time'],[13,'weather'],[15,'fps']])if(pressed(i))act(action);
 }
 for(const [i,action] of [[3,'camera'],[5,'time'],[9,'pause']])if(pressed(i))act(action);
 for(let i=0;i<16;i++)lastPadButtons[i]=down(i);
 gamepad={steer:clamp(steer+Number(down(15))-Number(down(14)),-1,1),gas:Math.max(btn(7),btn(0)),brake:Math.max(btn(6),btn(1)),
  service:down(4),horn:down(2),connected:true};
}
function manualInputs(){
 const any=(...k)=>k.some(a=>keys.has(a));
 const dir=Number(any('ArrowRight','KeyD')||touch.has('right'))-Number(any('ArrowLeft','KeyA')||touch.has('left'));
 return {
  steer:dir||gamepad.steer, gas:any('ArrowUp','KeyW')||touch.has('gas')?1:gamepad.gas,
  brake:any('ArrowDown','KeyS','Space')||touch.has('brake')?1:gamepad.brake,
  service:pulses.has('service')||keys.has('KeyF')||touch.has('service')||gamepad.service,
  horn:pulses.has('horn')||keys.has('KeyH')||gamepad.horn
 };
}
function openHelp(){
 helpFrom=phase;show('help');
}
$('start').onclick=()=>start(false,true);
$('demo').onclick=()=>start(true,true);
$('open-help').onclick=openHelp;$('pause-help').onclick=openHelp;$('help-back').onclick=()=>show(helpFrom);
$('pause').onclick=()=>act('pause');$('resume').onclick=()=>act('pause');
$('camera').onclick=()=>act('camera');$('pause-time').onclick=()=>act('time');$('pause-weather').onclick=()=>act('weather');
$('pause-fps').onclick=()=>act('fps');$('map-toggle').onclick=()=>act('map');
$('sound').onclick=()=>soundView(sound.toggle());
$('quit').onclick=home;$('result-home').onclick=home;$('again').onclick=()=>start(auto,false);
drawBest();show('menu',false);
if(autoEntry)start(true,false);

let last=0, elapsed=0, uiElapsed=0, fps=60, slow=0, lastShift=0, frames=0, latest=0;
let drawAvg=16.7;
const minSnapshots={spacing:Infinity, trafficStop:false};
function tick(timestamp){
 const dt=last?Math.max(.001,timestamp-last):1000/60;
 last=timestamp;
 drawAvg+=.06*(dt-drawAvg);
 if(frames>50&&dt<220&&(phase==='play'||phase==='menu')){
  if(drawAvg>22.25)slow+=dt;else slow=Math.max(0,slow-dt*2.3);
  const q=view.quality();
  if(slow>510&&q.index<view.levels.length-1&&timestamp-lastShift>1450){
   view.resize(q.index+1);lastShift=timestamp;slow=0;drawAvg=17.4;
  }
 }
 fps=1000/drawAvg;
 const frameSeconds=Math.min(.13,dt/1000);
 readGamepad();
 if(phase==='play'){
  elapsed+=frameSeconds;
  while(elapsed>=stepSeconds&&phase==='play'){
   lastInput=auto?autoInputs(run,controller):manualInputs();
   simulate(run,lastInput);
   pulses.clear();
   if(auto&&!run.completed&&run.time>=300)finish(run,false);
   const events=run.markers.splice(0);
   for(const e of events){
    ui.handleEvent(e);sound.effects(e.kind);
    if(e.kind!=='ai-horn'&&e.kind!=='player-horn'){
     lastEvents.push({time:+run.time.toFixed(3),...e});if(lastEvents.length>35)lastEvents.shift();
    }
   }
   if(run.completed)saveBest();
   elapsed-=stepSeconds;
  }
 }else elapsed=0;
 sound.update(run,phase==='play',lastInput.gas);
 view.draw(run,mode,frameSeconds,phase!=='menu'&&!(phase==='help'&&helpFrom==='menu'));
 recordQuality(timestamp);
 frames++;
 uiElapsed+=frameSeconds;
 if(uiElapsed>.052){
  const q=view.quality();
  ui.repaint(run,phase,mode,auto,Math.round(fps)+' FPS · 畫質'+q.label,uiElapsed);
  uiElapsed=0;
 }
 if(metrics){
  metrics.times.push(timestamp);
  if(timestamp-metrics.times[0]>=metrics.duration){
   const {times,resolve}=metrics;
   metrics=null;
   resolve({times,viewport:{width:innerWidth,height:innerHeight},quality:view.quality(),qualityHistory:qualityHistory.slice(),hardware:view.hardware});
  }
 }
 if(run.time>=latest+.39){
  const flow=trafficStats(run);
  latest=run.time;
  minSnapshots.spacing=Math.min(flow.minimumGap,minSnapshots.spacing);
  minSnapshots.trafficStop ||= flow.redQueue>0;
 }
 requestAnimationFrame(tick);
}
window.__ride={
 ready:true,
 snapshot:()=>({
  phase,auto,time:run.time,daylight:run.daylight,weather:run.weather,mode,checkpoints:run.next,
  checkpointNames:checkpoints.slice(0,run.next).map(c=>c.name),redLights:run.redLights,collisions:run.collisions,
  fuel:run.player.fuel,pumps:run.pumpCount,s:run.player.s,d:run.player.d,heading:run.player.heading,lean:run.player.lean,
  lapProgress:run.player.lapProgress,speed:run.player.speed,inTunnel:spanHas(tunnel,run.player.s),
  traffic:trafficStats(run),atLeastOneRedQueue:minSnapshots.trafficStop,minimumObservedTrafficGap:minSnapshots.spacing,
  quality:view.quality(),viewReady:renderState,frames,gamepad:gamepad.connected,sound:sound.status(),events:lastEvents.slice(),
  best:best?{...best}:null
 }),
 measure:duration=>new Promise((resolve,reject)=>{
  if(metrics){reject(new Error('已有畫格率量測進行中'));return;}
  metrics={times:[],resolve,duration};
 })
};
requestAnimationFrame(tick);
