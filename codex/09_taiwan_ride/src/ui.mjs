import {at,checkpoints,clamp,coastline,forwardDistance,signals,signalPhase,stations,track} from './route.mjs';

export const $=id=>document.getElementById(id);
export const timeLabel=t=>{
 const m=Math.floor(t/60),s=Math.floor(t%60);
 return m+':'+String(s).padStart(2,'0');
};
function islandMap(){
 const canvas=$('mini'),g=canvas.getContext('2d');
 const backing=document.createElement('canvas');backing.width=340;backing.height=404;
 const b=backing.getContext('2d'), x=n=>160+n*.286,z=n=>196+n*.310;
 const move=(ctx,p)=>ctx.moveTo(x(p.x),z(p.z));
 const next=(ctx,p)=>ctx.lineTo(x(p.x),z(p.z));
 b.fillStyle='#17343b';b.fillRect(0,0,340,404);
 b.strokeStyle='#315259';b.lineWidth=1;
 for(let p=20;p<340;p+=35){b.beginPath();b.moveTo(p,12);b.lineTo(p,390);b.stroke();}
 for(let p=16;p<400;p+=35){b.beginPath();b.moveTo(16,p);b.lineTo(324,p);b.stroke();}
 b.beginPath();move(b,coastline[0]);for(const p of coastline.slice(1))next(b,p);b.closePath();
 b.fillStyle='#437467';b.fill();b.strokeStyle='#84ab93';b.lineWidth=1.7;b.stroke();
 b.beginPath();move(b,track[0]);for(let i=3;i<track.length;i+=3)next(b,track[i]);b.closePath();
 b.strokeStyle='#e6c580';b.lineWidth=3.3;b.stroke();
 b.font='650 16px "Noto Sans TC","Microsoft JhengHei",sans-serif';b.fillStyle='#c8d8c8';
 b.fillText('北',29,43);
 b.beginPath();b.moveTo(36,51);b.lineTo(36,68);b.moveTo(30,59);b.lineTo(36,51);b.lineTo(42,59);b.strokeStyle='#b5c9ba';b.lineWidth=1.6;b.stroke();
 function diamond(ctx,p,r,fill){
  ctx.beginPath();ctx.moveTo(x(p.x),z(p.z)-r);ctx.lineTo(x(p.x)+r,z(p.z));ctx.lineTo(x(p.x),z(p.z)+r);ctx.lineTo(x(p.x)-r,z(p.z));ctx.closePath();ctx.fillStyle=fill;ctx.fill();
 }
 for(const s of stations)diamond(b,at(s.s),6.4,'#ffac76');
 const start=track[0];
 b.fillStyle='#c1dcc9';b.fillRect(x(start.x)-4,z(start.z)-4,8,8);
 b.font='550 16px "Noto Sans TC","Microsoft JhengHei",sans-serif';
 b.fillStyle='#bfcfc6';b.fillText('◆ 油站',23,375);b.fillText('■ 起終點',120,375);
 return run=>{
  g.drawImage(backing,0,0);
  for(const c of run.traffic){
   const p=at(c.s);
   g.fillStyle=c.dir===1?'#adc9bd':'#8caaa0';
   g.beginPath();g.arc(x(p.x)+c.dir*2.7,z(p.z),1.25,0,Math.PI*2);g.fill();
  }
  for(const [i,c] of checkpoints.entries()){
   const p=at(c.s);
   const cx=x(p.x),cy=z(p.z);
   g.beginPath();g.arc(cx,cy,i===run.next?9.8:7.8,0,Math.PI*2);
   g.fillStyle=i<run.next?'#95e0bc':i===run.next?'#ffdb94':'#acc4bb';g.fill();
   g.lineWidth=1.8;g.strokeStyle='#204447';g.stroke();
   g.fillStyle='#153237';g.font='750 12px "Noto Sans TC",sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(i+1,cx,cy+.8);
  }
  const p=run.player;
  g.save();g.translate(x(p.x),z(p.z));g.rotate(Math.atan2(p.vz,p.vx)+Math.PI/2);
  g.beginPath();g.moveTo(0,-13);g.lineTo(7,7);g.lineTo(0,4);g.lineTo(-7,7);g.closePath();
  g.fillStyle='#f7f1db';g.fill();g.strokeStyle='#3c5048';g.lineWidth=2;g.stroke();g.restore();
 };
}
const weatherSvg={
 clear:'<path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2m0-14-2 2M7 17l-2 2"/><circle cx="12" cy="12" r="4"/>',
 rain:'<path d="M5 15h14a4 4 0 1 0-1-8 5 5 0 0 0-9-1 4 4 0 1 0-4 9Zm3 3-1 3m6-3-1 3m6-3-1 3"/>',
 fog:'<path d="M4 9h16M2 13h20M5 17h14M8 5h8"/>'
};
const weatherText={clear:'晴天',rain:'雨天',fog:'起霧'};
export function makeUI(){
 const map=islandMap();
 const ticks=$('dial-ticks'),progress=[...$('progress').children];
 for(let i=0;i<=12;i++){
  const a=(143+i*21.2)/180*Math.PI;
  const tag=document.createElementNS('http://www.w3.org/2000/svg','line');
  const pos=radius=>[73+Math.cos(a)*radius,62+Math.sin(a)*radius];
  const [x1,y1]=pos(50),[x2,y2]=pos(i%3===0?43:47);
  for(const [k,v] of Object.entries({x1,y1,x2,y2,stroke:i%3===0?'#c0c2aa':'#809e91','stroke-width':i%3===0?1.6:1.1}))tag.setAttribute(k,v);
  ticks.append(tag);
 }
 let previousWeather='',weatherClock=0,messageTimer=0,instructionUntil=0;
 function status(text,bad=false){
  $('message').textContent=text;
  $('message').classList.toggle('bad',bad);
  $('message').hidden=!text;messageTimer=text?2.9:0;
 }
 function handleEvent(e){
  if(!e.text)return;
  if(e.kind==='collision'){
   const element=$('glass');element.classList.remove('hit');
   requestAnimationFrame(()=>element.classList.add('hit'));
  }
  if(e.kind!=='result')status(e.text,e.kind==='violation'||e.kind==='collision');
 }
 function repaint(run,phase,mode,auto,fpsText,frameDt){
  const p=run.player;
  if(messageTimer>0&&phase==='play'){
   messageTimer-=frameDt;
   if(messageTimer<=0)$('message').hidden=true;
  }
  if(phase!=='play'&&phase!=='pause'&&phase!=='finished')return;
  const h=Math.floor(run.daylight),m=Math.floor((run.daylight-h)*60);
  $('hud-time').textContent=String(h).padStart(2,'0')+':'+String(m).padStart(2,'0');
  if(previousWeather!==run.weather){
   $('weather').innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+weatherSvg[run.weather]+'</svg>'+weatherText[run.weather];
   previousWeather=run.weather;
  }
  $('tour-mode').textContent=auto?'自動示範':'下一個打卡點';
  $('checkpoint-count').textContent=run.next+'／'+checkpoints.length;
  const goal=checkpoints[run.next];
  $('next-name').textContent=goal?.name??'回到出發點';
  const dist=forwardDistance(p.s,goal?.s??0);
  $('next-detail').textContent=phase==='finished'?'本趟旅程已結束':(dist<2150?'還有 '+Math.round(dist)+' 公尺':'打卡線就在前方');
  for(let i=0;i<progress.length;i++)progress[i].className=i<run.next?'done':i===run.next?'current':'';
  $('speed').textContent=Math.round(p.speed*3.6);
  $('gauge-color').setAttribute('stroke-dasharray',clamp(p.speed*3.6/120*100,0,100)+' 100');
  $('fuel-pct').textContent=Math.ceil(p.fuel)+'%';
  $('fuel-fill').style.width=p.fuel.toFixed(1)+'%';
  $('fuel-fill').classList.toggle('low',p.fuel<25);
  if(fpsText&&!$('fps').hidden)$('fps').textContent=fpsText;
  if(run.time>=weatherClock||phase==='finished'){map(run);weatherClock=run.time+.098;}
  const hint=$('traffic-hint'),station=stations.find(s=>Math.min(forwardDistance(p.s,s.s),forwardDistance(s.s,p.s))<10.5);
  const near=signals.map(s=>[s,forwardDistance(p.s,s.s)]).sort((a,b)=>a[1]-b[1])[0];
  if(station){
   hint.innerHTML=p.speed>2.1?station.name+' · 請先煞停':station.name+' · 按 F 或加油鍵';
   hint.hidden=false;
  }else if(near&&near[1]<47){
   const phase=signalPhase(near[0],run.time);
   const label={red:'紅燈',green:'綠燈',amber:'黃燈'}[phase.color];
   hint.innerHTML='<i class="traffic-eye '+phase.color+'"></i>'+near[0].name+' · '+label+' '+Math.ceil(phase.remaining)+' 秒';
   hint.hidden=false;
  }else hint.hidden=true;
  const lowFuel=p.fuel<23;
  $('instruction').classList.toggle('notice',lowFuel);
  $('instruction').textContent=lowFuel?'燃油偏低 · 小地圖上的橘色菱形是加油站':'方向鍵騎車 · C 視角 · T 時間 · Y 天氣';
  $('instruction').hidden=!lowFuel&&run.time>instructionUntil;
  $('camera').setAttribute('aria-pressed',String(mode==='first'));
 }
 return {map,status,handleEvent,repaint,reset:()=>{weatherClock=0;instructionUntil=12;status('');}};
}

export function showResult(run,grade,best,newRecord,auto){
 const d=run.result;
 $('result-title').textContent=d.finished?'環島完成':'旅程尚未完成';
 $('grade').textContent=grade;
 $('result-copy').textContent=d.finished?(auto?'自動示範已完成全程。':'你已完成五處打卡並回到出發點。'):'可以從起點再挑戰一次。';
 const time=timeLabel(d.seconds)+'';
 const stats=[['總時間',time],['打卡',d.checkpoints+'／5'],['違規',d.redLights+' 次'],['碰撞',d.collisions+' 次']];
 $('result-stats').replaceChildren(...stats.map(([label,score])=>{
  const li=document.createElement('li'),strong=document.createElement('strong');strong.textContent=score;li.append(label,strong);return li;
 }));
 $('result-route').replaceChildren(...checkpoints.map((c,i)=>{
  const tag=document.createElement('span');tag.textContent=(i<d.checkpoints?'✓ ':'')+c.name;tag.classList.toggle('missed',i>=d.checkpoints);return tag;
 }));
 $('result-best').textContent=newRecord?'已儲存本機最佳紀錄。':best?'本機最佳 '+best.grade+' · '+timeLabel(best.seconds):'完成環島後可儲存本機紀錄。';
}
