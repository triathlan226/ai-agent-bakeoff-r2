import * as THREE from '__THREE__';
import { GLTFLoader } from '__LOADER__';
import { OrbitControls } from '__CONTROLS__';

const $=id=>document.getElementById(id);
const canvas=$('canvas');
const labels={45:'斜視',front:'正面',side:'側面',top:'俯視'};
const capture=new URLSearchParams(location.search).get('capture');
if(labels[capture])document.body.classList.add('capture');
async function start(){
 const renderer=new THREE.WebGLRenderer({canvas,antialias:true});
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=THREE.PCFShadowMap;
 renderer.toneMapping=THREE.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.17;
 const scene=new THREE.Scene();
 scene.background=new THREE.Color('#23323a');
 const camera=new THREE.OrthographicCamera(-4.8,4.8,3,-3,.01,90);
 const controls=new OrbitControls(camera,canvas);
 controls.minZoom=.50;controls.maxZoom=4;
 controls.enableDamping=true;
 scene.add(new THREE.HemisphereLight('#fff1d9','#7098b0',2.12));
 const key=new THREE.DirectionalLight('#ffe4c0',3.12);
 key.position.set(-4,8,6);
 key.castShadow=true;key.shadow.mapSize.set(2048,2048);
 Object.assign(key.shadow.camera,{left:-6,right:6,top:6,bottom:-6,near:.5,far:22});
 key.shadow.bias=-.0004;
 key.shadow.normalBias=.022;
 scene.add(key);
 const fill=new THREE.DirectionalLight('#9cc9ed',1.45);
 fill.position.set(7,3,-4);scene.add(fill);
 const floor=new THREE.Mesh(new THREE.PlaneGeometry(100,100),new THREE.MeshStandardMaterial({color:'#3b4d55',roughness:.89}));
 floor.rotation.x=-Math.PI/2;floor.position.y=-.425;floor.receiveShadow=true;scene.add(floor);
 const b64=$('binary').textContent.trim();
 const bytes=Uint8Array.from(atob(b64),v=>v.charCodeAt(0));
 const data=await new GLTFLoader().parseAsync(bytes.buffer,'');
 const group=data.scene;
 scene.add(group);
 let triangles=0, nodes=0;
 group.traverse(o=>{
  if(o===group)return;
  nodes++;
  if(o.isMesh){o.castShadow=true;o.receiveShadow=true;triangles+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;}
 });
 const box=new THREE.Box3().setFromObject(group);
 const size=box.getSize(new THREE.Vector3());
 const makeTree=objects=>{
  const list=document.createElement('ul');
  for(const object of objects){
   const item=document.createElement('li'), name=object.userData.name||object.name;
   if(object.children.length){
    const details=document.createElement('details'), summary=document.createElement('summary');
    summary.textContent=name;
    details.append(summary,makeTree(object.children));item.append(details);
   }else item.textContent=name;
   list.append(item);
  }
  return list;
 };
 $('tree').append(makeTree(group.children));
 $('status').textContent=nodes.toLocaleString('zh-TW')+' 個節點 · '+triangles.toLocaleString('zh-TW')+' 個三角面';
 const cameras={
  45:[[7.5,6.0,9.4],[0,1.02,0],1.10],
  front:[[0,1.82,10],[0,1.82,0],1.30],
  side:[[10,1.82,0],[0,1.82,0],1.31],
  top:[[0,11,.0001],[0,0,0],1.24]
 };
 function resize(){
  const {width,height}=canvas.getBoundingClientRect();
  const ratio=width/Math.max(1,height);
  const halfHeight=Math.max(3.12,3.9/ratio);
  camera.left=-halfHeight*ratio;camera.right=halfHeight*ratio;camera.top=halfHeight;camera.bottom=-halfHeight;
  camera.updateProjectionMatrix();renderer.setSize(width,height,false);
 }
 function setView(which){
  const [pos,target,zoom]=cameras[which];
  camera.position.fromArray(pos);controls.target.fromArray(target);
  camera.zoom=zoom;camera.updateProjectionMatrix();controls.update();
  for(const button of document.querySelectorAll('[data-view]'))button.setAttribute('aria-pressed',String(button.dataset.view===which));
  $('capture').textContent=labels[which]+' · 正交投影';
 }
 new ResizeObserver(resize).observe(canvas);
 for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>setView(b.dataset.view);
 resize();setView(labels[capture]?capture:'45');
 function draw(){ controls.update();renderer.render(scene,camera);requestAnimationFrame(draw); }
 renderer.render(scene,camera);
 window.__viewer={ready:true,nodes,triangles,dimensions:{x:size.x,y:size.y,z:size.z},materials:[...new Set(data.parser.json.materials.map(m=>m.name))],view:()=>({zoom:camera.zoom,position:camera.position.toArray()})};
 draw();
}
start().catch(error=>{
 $('status').textContent='模型載入失敗。'+error.message;
 window.__viewer={ready:false,error:error.message};
 console.error(error);
});
