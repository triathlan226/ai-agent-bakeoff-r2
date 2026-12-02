import {clamp} from './route.mjs';
import {seeded} from './geometry.mjs';

export function synth(){
 let context=null, master=null, throttleTone=null, thread=null, throttleGain=null,
  engineFilter=null, rainGain=null, enabled=false, nextNote=0, beat=0, rpm=0;
 const melody=[55,62,67,69,71,67,64,62,57,64,69,74,71,69,64,62];
 const low=[43,45,40,47];
 function ramp(param,target,speed=.08){param.setTargetAtTime(target,context.currentTime,speed);}
 function init(){
  context=new AudioContext();
  master=context.createGain();master.gain.value=0;master.connect(context.destination);
  throttleGain=context.createGain();throttleGain.gain.value=0;
  engineFilter=context.createBiquadFilter();engineFilter.type='lowpass';engineFilter.frequency.value=130;engineFilter.Q.value=.25;
  throttleGain.connect(engineFilter).connect(master);
  throttleTone=context.createOscillator();throttleTone.type='triangle';throttleTone.frequency.value=49;throttleTone.connect(throttleGain);throttleTone.start();
  thread=context.createOscillator();thread.type='sawtooth';thread.frequency.value=24;
  const threadMix=context.createGain();threadMix.gain.value=.37;thread.connect(threadMix).connect(throttleGain);thread.start();
  const rand=seeded(21182), len=2*context.sampleRate;
  const buffer=context.createBuffer(1,len,context.sampleRate);
  const samples=buffer.getChannelData(0);
  for(let i=0;i<len;i++)samples[i]=(rand()*2-1)*.8;
  const noise=context.createBufferSource();noise.buffer=buffer;noise.loop=true;
  const high=context.createBiquadFilter();high.type='highpass';high.frequency.value=550;
  const lowpass=context.createBiquadFilter();lowpass.type='lowpass';lowpass.frequency.value=3300;
  rainGain=context.createGain();rainGain.gain.value=0;
  noise.connect(high).connect(lowpass).connect(rainGain).connect(master);noise.start();
 }
 function set(value){
  if(!value&&!context){enabled=false;return enabled;}
  try{
   if(!context)init();
   if(value)context.resume().catch(()=>{});
   enabled=value;
   ramp(master.gain,enabled?.48:0,.09);
  }catch{enabled=false;}
  return enabled;
 }
 function note(freq,type,at,attack,duration,gain,endFreq=freq){
  if(!enabled||!context)return;
  const o=context.createOscillator(),g=context.createGain();
  o.type=type;
  o.frequency.setValueAtTime(freq,at);
  if(endFreq!==freq)o.frequency.exponentialRampToValueAtTime(endFreq,at+duration);
  g.gain.setValueAtTime(.0001,at);
  g.gain.exponentialRampToValueAtTime(gain,at+attack);
  g.gain.exponentialRampToValueAtTime(.0001,at+duration);
  o.connect(g).connect(master);o.start(at);o.stop(at+duration+.015);
 }
 const pitch=midi=>440*2**((midi-69)/12);
 function update(run,active,gas){
  if(!context)return;
  const p=run.player;
  rpm=51+p.speed*3.67+gas*19;
  ramp(throttleTone.frequency,rpm,.045);ramp(thread.frequency,rpm*.50,.08);
  ramp(engineFilter.frequency,165+p.speed*12+gas*95,.09);
  ramp(throttleGain.gain,active?.035+gas*.037+p.speed*.0016:0,.12);
  ramp(rainGain.gain,run.weather==='rain'&&active?.125:0,.2);
  if(!enabled||!active||context.state!=='running'){nextNote=context.currentTime+.10;return}
  if(nextNote<context.currentTime)nextNote=context.currentTime+.025;
  if(context.currentTime+.085<nextNote)return;
  const f=pitch(melody[beat%melody.length]);
  note(f,'triangle',nextNote,.025,.62,.043);
  if(beat%2===0)note(f*2,'sine',nextNote+.025,.045,.44,.014);
  if(beat%4===0)note(pitch(low[Math.floor(beat/4)%4]),'sine',nextNote,.039,1.07,.058);
  beat++;nextNote+=.374;
 }
 function effects(kind){
  if(!context||!enabled)return;
  const t=context.currentTime;
  if(kind==='checkpoint'||kind==='service'){
   [440,554.37,659.25,880].slice(0,kind==='service'?3:4).forEach((f,i)=>note(f,'sine',t+i*.10,.024,.55,.21));
  }else if(kind==='player-horn'||kind==='ai-horn'){
   const f=kind==='player-horn'?376:303;
   note(f,'triangle',t,.018,.39,.21);
   note(f*1.34,'sine',t+.015,.020,.39,.115);
  }else if(kind==='collision'){
   note(104,'triangle',t,.01,.26,.24,49);
  }else if(kind==='violation'){
   note(248,'sine',t,.014,.18,.12); note(178,'sine',t+.18,.01,.30,.13);
  }else if(kind==='result'){
   [261.63,329.63,392,523.25].forEach((f,i)=>note(f,'triangle',t+i*.13,.05,.79,.145));
  }
 }
 return {set,update,effects,status:()=>({enabled,context:context?.state??'尚未啟動',rpm:+rpm.toFixed(1)}),toggle:()=>set(!enabled)};
}
