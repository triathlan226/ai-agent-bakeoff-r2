import { at, checkpoints, heightAt, lakes } from './route.mjs';
import { indexedSurface, addFace, sign, transformPoint, span } from './geometry.mjs';
import * as T from 'three';

export function tree(batch,x,y,z,size,type=0){
 if(type===2){
  batch.add('pole',x,y+size*.42,z,.30*size,.90*size,.30*size,'#8d7653');
  for(let j=0;j<5;j++){
   const angle=j*1.256+.34;
   batch.add('rock',x+Math.sin(angle)*size*.37,y+size*.82,z+Math.cos(angle)*size*.37,.51*size,.18*size,1.21*size,j%2?'#698b58':'#7e9f5d',angle,.29);
  }
  return;
 }
 const tint=type===1?['#38685d','#407768','#548a73']:['#447755','#4f8c62','#649964'];
 batch.add('pole',x,y+size*.32,z,.137*size,.65*size,.137*size,'#765c47');
 if(type===1){
  for(let i=0;i<3;i++)batch.add('cone',x,y+size*(.48+i*.237),z,size*(.82-i*.21),size*(.65-i*.10),size*(.82-i*.21),tint[i],.12+i*.43);
 }else{
  batch.add('rock',x,y+size*.72,z,size*.92,size*.82,size*.90,tint[0],.48);
  batch.add('rock',x-size*.16,y+size*.86,z+size*.15,size*.67,size*.67,size*.67,tint[1],1.22);
  batch.add('rock',x+size*.16,y+size*.80,z-size*.14,size*.64,size*.64,size*.64,tint[2],.32);
 }
}

function tower101(batch,scene,rand){
 const check=checkpoints[0], p=at(check.s+10,-27);
 const ground=heightAt(p.x,p.z),x=p.x,z=p.z;
 batch.add('box',x,ground+.6,z,19,1.3,18,'#d6c2a2');
 batch.add('box',x,ground+3.3,z,14,6,14,'#6f9b8f');
 batch.add('box',x,ground+7.4,z,9.0,8.3,9.0,'#487b79');
 batch.add('box',x,ground+8.15,z,9.8,.46,9.8,'#e0c494');
 for(let i=0;i<8;i++){
  const y=ground+13.1+i*6.55, size=12.5-i*.35;
  batch.add('stage',x,y,z,size,6.33,size,'#36726f');
  batch.add('box',x,y+3.02,z,size*.94,.47,size*.94,'#79a89a');
  batch.add('box',x,y+3.28,z,size*.78,.17,size*.78,'#ccbc90');
  for(let j=-2;j<=2;j++){
   const ox=j*size*.12;
   for(let k=0;k<3;k++){
    const cy=y-1.25+k*1.46, limit=size*(.35+(k*.025));
    const color=rand()<.35?'#d3cd9b':'#78a8a0';
    batch.add('window',x+ox,cy,z+limit,.44,.44,.13,color);
    batch.add('window',x+limit,cy,z+ox,.13,.44,.44,color);
   }
  }
 }
 batch.add('box',x,ground+65,z,4.1,6,4.1,'#659a96');
 batch.add('pole',x,ground+73,z,.75,13,.75,'#d7c5a1');
 batch.add('orb',x,ground+80,z,1.04,1.04,1.04,'#f0ca9c');
 const gate=at(check.s+5,-12.5);
 sign(scene,{...gate,y:heightAt(gate.x,gate.z)+3.0},gate.heading+Math.PI,['台北 101','信義市街'],{w:9.8,h:3.7});
}

function lake(batch,scene){
 const positions=[],colors=[],color=new T.Color('#51a7b2');
 for(const lake of lakes){
  const center={x:lake.x,z:lake.z,y:9.5};
  for(let i=0;i<49;i++){
   const points=[i,i+1].map(j=>{
    const a=j*2*Math.PI/49;
    const ripple=1+.048*Math.cos(5*a)+.045*Math.sin(9*a);
    return {x:lake.x+Math.cos(a)*lake.rx*ripple,z:lake.z+Math.sin(a)*lake.rz*ripple,y:9.5};
   });
   addFace(positions,colors,center,...points,color.clone().lerp(new T.Color('#a0d0c2'),(i%3)*.037));
  }
 }
 indexedSurface(scene,positions,colors,new T.MeshLambertMaterial({vertexColors:true}));
 for(let i=0;i<17;i++){
  const lake=lakes[i%2],angle=i*2.399;
  const x=lake.x+Math.cos(angle)*lake.rx*.8,z=lake.z+Math.sin(angle)*lake.rz*.81;
  batch.add('box',x,9.55,z,1.1,.018,5+(i%4)*1.05,'#9ad1c8',angle*.16);
 }
 const near=at(checkpoints[1].s+18,-24);
 const p={...near,y:heightAt(near.x,near.z)};
 batch.add('box',p.x,p.y+.33,p.z,9,.6,9,'#c2b391');
 for(const a of [-2.7,2.7])for(const b of [-2.7,2.7])
  batch.add('pole',p.x+a,p.y+2.45,p.z+b,.47,4.4,.47,'#9b614c');
 batch.add('roof',p.x,p.y+5.1,p.z,8.0,3.15,8.3,'#a14f42');
 batch.add('roof',p.x,p.y+6.73,p.z,5.6,2.6,5.6,'#ba6150',Math.PI/2);
 batch.add('orb',p.x,p.y+8.07,p.z,.62,.62,.62,'#f1c474');
 for(const [x,z,a] of [[-116,-136,.28],[-98,-155,1.42],[-129,-111,2.05]]){
  batch.add('stage',x,9.64,z,3.5,.38,9.6,'#bd7856',a);
  batch.add('box',x,9.94,z,2.5,.38,4.4,'#efe1b1',a);
 }
}

function alishan(batch,scene){
 const landmark=checkpoints[2], n=at(landmark.s+23,18.6), yaw=n.heading;
 const p={...n,y:heightAt(n.x,n.z)};
 const train=(lx,lz,y,sx,sy,sz,kind,color)=>{
  const o=transformPoint(p,yaw,lx,lz,y);
  batch.add(kind,o.x,o.y,o.z,sx,sy,sz,color,yaw);
 };
 train(0,0,.4,9.6,.6,54,'box','#bca88c');
 for(const offset of [-1.2,1.2]){
  for(let n=-21;n<=21;n+=4)train(offset,n,.65,.23,.16,4.05,'box','#82786c');
 }
 for(let n=-25;n<=25;n+=2.4)train(0,n,.56,3.8,.16,.38,'box','#7c6352');
 for(const [i,z] of [-14,-2.3,9.4,21].entries()){
  train(0,z,2.05,3.45,2.55,11.2,'box',i===3?'#9e4b3b':'#b75547');
  train(0,z,3.44,3.77,.41,11.45,'box','#e8c497');
  train(0,z,.93,3.79,.34,11.35,'box','#473b38');
  for(const side of [-1,1])for(let j=-4;j<=4;j+=2)
    train(side*1.75,z+j,2.42,.055,.95,1.44,'window','#f4d3a1');
  for(const side of [-1,1])for(const d of [-3.6,3.6])
    train(side*1.48,z+d,.84,.52,.87,.87,'drum','#403e3d');
 }
 const yard=at(landmark.s+18,-16);const y=heightAt(yard.x,yard.z);
 batch.add('box',yard.x,y+1.9,yard.z,12.2,3.8,7.4,'#bc8665',yaw+Math.PI/2);
 batch.add('roof',yard.x,y+4.25,yard.z,13.3,2.3,8.7,'#795044',yaw+Math.PI/2);
 sign(scene,{...yard,y:y+3.1,z:yard.z-1.0},yaw+Math.PI,['阿里山車站','林業鐵路 · 登山列車'],{w:10,h:3.55,bg:'#834c3f'});
}

function kenting(batch,scene){
 const near=at(checkpoints[3].s+16,19);
 const x=near.x,z=near.z,y=heightAt(x,z);
 batch.add('disc',x,y+.33,z,12,.66,12,'#e3d8b5');
 batch.add('drum',x,y+2.5,z,6.4,4.8,6.4,'#eee6ce');
 batch.add('drum',x,y+10.55,z,4.8,15,4.8,'#f6eddd');
 batch.add('disc',x,y+18.05,z,5.7,.61,5.7,'#45565b');
 batch.add('disc',x,y+19.09,z,3.88,1.9,3.88,'#d4b57d');
 batch.add('lamp',x,y+19.03,z,2.87,1.0,2.87,'#ffcb7e');
 batch.add('cone',x,y+21.0,z,5.15,2.2,5.15,'#606767');
 batch.add('pole',x,y+22.35,z,.30,1.8,.30,'#6e7568');
 for(let i=0;i<10;i++){
  const a=i*.628;
  batch.add('pole',x+Math.cos(a)*2.7,y+18.6,z+Math.sin(a)*2.7,.13,.8,.13,'#4b5757');
 }
 const b=at(checkpoints[3].s+6,-13);
 batch.add('box',b.x,heightAt(b.x,b.z)+.85,b.z,3.4,1.85,2.9,'#d7d0ae');
 for(let i=0;i<13;i++){
  const p=at(checkpoints[3].s-42+i*7,i%2===0?18:-16);
  tree(batch,p.x,heightAt(p.x,p.z),p.z,4+i%3*.63,2);
 }
}
function taroko(batch,scene){
 const c=checkpoints[4], p=at(c.s+11,-16.3);
 p.y=heightAt(p.x,p.z);
 const gate=(lx,lz,y,sx,sy,sz,kind,color)=>{
  const o=transformPoint(p,p.heading,lx,lz,y);
  batch.add(kind,o.x,o.y,o.z,sx,sy,sz,color,p.heading);
 };
 gate(0,0,.34,18,.64,9.6,'box','#bbb7a0');
 for(const x of [-7,-3.1,3.1,7]){
  gate(x,0,2.97,1.27,5.6,1.35,'box','#a75c4d');
  gate(x,0,.58,1.73,.49,1.83,'box','#c5bc9f');
 }
 gate(0,0,5.58,15.9,1.12,2.04,'box','#e5d7b0');
 gate(0,0,6.9,18.4,2.5,4.51,'roof','#5b7470');
 gate(0,0,8.22,11.80,.32,.64,'box','#b07250');
 gate(0,0,8.01,9.0,1.55,3.51,'roof','#76918a');
 for(const side of [-1,1])gate(side*9,0,6.18,2.5,.32,2.0,'box','#b47252');
 const board=transformPoint(p,p.heading,0,-1.1,5.55);
 sign(scene,board,p.heading+Math.PI,['太魯閣'],{w:6.1,h:1.45,bg:'#6a514c',emphasis:56});
 for(let i=0;i<12;i++){
  const r=at(c.s-42+i*10,-27-(i%3)*6),h=heightAt(r.x,r.z);
  batch.add('rock',r.x,h+6.8+i%4*1.8,r.z,18.0+i%3*4,26.2+i%4*5,18.9,i%2?'#8eaba0':'#a2ada4',i*.68,0,.09);
  batch.add('rock',r.x-6,h+5.5,r.z+5,18,28,12,'#819b95',i*.47);
 }
}
export function makeLandmarks(batch,scene,rand){
 tower101(batch,scene,rand);
 lake(batch,scene);
 alishan(batch,scene);
 kenting(batch,scene);
 taroko(batch,scene);
 for(const [i,c] of checkpoints.entries()){
  const p=at(c.s,10.0),h=Math.max(p.y-.2,heightAt(p.x,p.z));
  batch.add('pole',p.x,h+1.68,p.z,.22,3.58,.22,'#e5ddd1');
  batch.add('disc',p.x,h+.13,p.z,1.65,.26,1.65,'#b1ad89');
  sign(scene,{x:p.x,z:p.z,y:h+3.35},p.heading+Math.PI,[c.name,'環島打卡點'],{w:i===3?7.3:6.8,h:2.75,bg:'#2e6861',emphasis:58});
 }
}
