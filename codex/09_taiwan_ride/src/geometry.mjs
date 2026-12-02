import * as T from 'three';

const prism=new T.BufferGeometry();
const corners=[[-.5,-.5,-.5],[.5,-.5,-.5],[0,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[0,.5,.5]];
const triangles=[[0,1,2],[5,4,3],[0,3,4],[0,4,1],[0,2,5],[0,5,3],[1,4,5],[1,5,2]];
prism.setAttribute('position',new T.Float32BufferAttribute(triangles.flatMap(face=>face.flatMap(i=>corners[i])),3));
prism.computeVertexNormals();

export const geos={
 box:new T.BoxGeometry(1,1,1),
 pole:new T.CylinderGeometry(.5,.5,1,8),
 cone:new T.ConeGeometry(.5,1,7),
 disc:new T.CylinderGeometry(.5,.5,1,16),
 rock:new T.IcosahedronGeometry(.5,0),
 orb:new T.SphereGeometry(.5,10,6),
 drum:new T.CylinderGeometry(.5,.63,1,12),
 stage:new T.CylinderGeometry(.66,.47,1,4,1,false,Math.PI*.25),
 roof:prism,
};
const parts=new T.Object3D();
const paint=new T.Color();
export function stamp(mesh,i,x,y,z,sx,sy,sz,ry=0,rx=0,rz=0,color=null){
 parts.position.set(x,y,z);parts.scale.set(sx,sy,sz);parts.rotation.set(rx,ry,rz,'YXZ');parts.updateMatrix();
 mesh.setMatrixAt(i,parts.matrix);
 if(color!==null)mesh.setColorAt(i,paint.set(color));
}
export function seeded(initial){
 let value=initial>>>0;
 return ()=>{value=(Math.imul(value,1664525)+1013904223)>>>0;return value/4294967296;};
}
export class Batch {
 constructor(){this.groups=new Map();this.windows=null;this.lamps=null;this.roofLight=null}
 add(kind,x,y,z,sx,sy,sz,color,ry=0,rx=0,rz=0){
  if(!this.groups.has(kind))this.groups.set(kind,[]);
  this.groups.get(kind).push([x,y,z,sx,sy,sz,ry,rx,rz,color]);
 }
 flush(scene){
  for(const [kind,items] of this.groups){
   const geometry=(kind==='window'||kind==='lamp'||kind==='roofLight')?geos.box:geos[kind];
   const mat=(kind==='window'||kind==='lamp'||kind==='roofLight')
    ?new T.MeshLambertMaterial({color:'#ffffff',emissive:'#000000'}):new T.MeshLambertMaterial({color:'#ffffff',flatShading:true,side:kind==='roof'?T.DoubleSide:T.FrontSide});
   if(kind==='window')this.windows=mat;
   if(kind==='lamp')this.lamps=mat;
   if(kind==='roofLight')this.roofLight=mat;
   const mesh=new T.InstancedMesh(geometry,mat,items.length);
   for(let i=0;i<items.length;i++)stamp(mesh,i,...items[i]);
   mesh.instanceMatrix.needsUpdate=true;
   if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
   mesh.computeBoundingSphere();
   scene.add(mesh);
  }
 }
}
export function transformPoint(center,yaw,lx,lz,w=0){
 return {x:center.x+Math.cos(yaw)*lx+Math.sin(yaw)*lz,z:center.z-Math.sin(yaw)*lx+Math.cos(yaw)*lz,y:center.y+w};
}
export function span(batch,kind,a,b,thick,depth,color){
 const dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z;
 const size=Math.hypot(dx,dy,dz);
 if(size<.001)return;
 const a1=Math.atan2(dx,dz), a2=-Math.asin(dy/size);
 batch.add(kind,(a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2,thick,depth,size,color,a1,a2);
}
export function sign(scene, pos, yaw, lines, options={}){
 const {w=10,h=4,bg='#1b5d5b',fg='#f4f2d9',border='#dfebc9',emphasis=options.wide?33:44}=options;
 const tex=document.createElement('canvas');tex.width=512;tex.height=208;
 const g=tex.getContext('2d');
 g.fillStyle=bg;g.fillRect(0,0,512,208);
 g.strokeStyle=border;g.lineWidth=9;g.strokeRect(9,9,494,190);
 g.textAlign='center';g.textBaseline='middle';
 g.fillStyle=fg;g.font='750 '+emphasis+'px "Noto Sans TC","Microsoft JhengHei",sans-serif';
 g.fillText(lines[0],256,lines.length===1?104:80,454);
 if(lines.length>1){
  g.font='600 30px "Noto Sans TC","Microsoft JhengHei",sans-serif';g.globalAlpha=.87;
  g.fillText(lines[1],256,139,454);
 }
 const map=new T.CanvasTexture(tex);map.colorSpace=T.SRGBColorSpace;
 map.anisotropy=2;
 const quad=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:'#e4ead0',map,side:T.DoubleSide}));
 quad.position.set(pos.x,pos.y,pos.z);quad.rotation.y=yaw;
 scene.add(quad);
 return quad;
}
export function indexedSurface(scene,positions,colors,mat){
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 if(colors)geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 geo.computeVertexNormals();
 const mesh=new T.Mesh(geo,mat);scene.add(mesh);return mesh;
}
export function addFace(positions,colors,a,b,c,color){
 const normalY=(b.z-a.z)*(c.x-a.x)-(b.x-a.x)*(c.z-a.z);
 const order=normalY<0?[a,c,b]:[a,b,c];
 for(const {x,y,z} of order){
  positions.push(x,y,z);
  if(colors)colors.push(color.r,color.g,color.b);
 }
}
