// Crowd: every avatar's bone matrices are baked to a texture once, then the whole crowd is instanced.
import * as THREE from 'three';
import {U} from './env.js';
const M4=new THREE.Matrix4(),Q=new THREE.Quaternion(),P3=new THREE.Vector3(),S1=new THREE.Vector3(1,1,1),UP=new THREE.Vector3(0,1,0),qa=new THREE.Quaternion(),qb=new THREE.Quaternion();
export class Clips{constructor(meta,buf){this.m=meta;const n=meta.bones.length,F=meta.frames;this.q=new Int16Array(buf,0,F*n*4);this.t=new Int16Array(buf,F*n*8,F*3);this.n=n}
 rig(root,rigName){const b=new Map();root.traverse(o=>b.set(o.userData.name||o.name,o));const L=this.m.bones.map(k=>k==='Bip01'&&rigName?b.get(rigName):b.get(k));return{L,root:b.get(rigName||'Bip01')}}
 len(c){return this.m.clips[c][2]}
 // pose a rig at a time; w<1 blends over what is already there
 pose(R,c,t,w=1,loop=true){const[f0,n,L]=this.m.clips[c];let u=(loop?((t%L)+L)%L:Math.min(L,t))/L*(n-1);const a=f0+Math.floor(u),b=Math.min(f0+n-1,a+1),f=u-Math.floor(u),N=this.n,q=this.q;for(let i=0;i<N;i++){const o=R.L[i];if(!o)continue;const x=(a*N+i)*4,y=(b*N+i)*4;qa.set(q[x],q[x+1],q[x+2],q[x+3]).normalize();if(f>.01)qa.slerp(qb.set(q[y],q[y+1],q[y+2],q[y+3]).normalize(),f);if(w<1)o.quaternion.slerp(qa,w);else o.quaternion.copy(qa)}
  const T=this.t,g=(k,s)=>s+(((T[a*3+k]*(1-f)+T[b*3+k]*f)/8000)-s)*w,p=R.root.position;p.set(g(0,p.x),g(1,p.y),g(2,p.z))}}
const SK=`attribute vec4 skinIndex,skinWeight;attribute vec3 aFr;uniform sampler2D tB;mat4 bm(float j,int f){int k=int(j+.5)*3;vec4 a=texelFetch(tB,ivec2(k,f),0),b=texelFetch(tB,ivec2(k+1,f),0),c=texelFetch(tB,ivec2(k+2,f),0);return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.);}
mat4 sm(int f){return bm(skinIndex.x,f)*skinWeight.x+bm(skinIndex.y,f)*skinWeight.y+bm(skinIndex.z,f)*skinWeight.z+bm(skinIndex.w,f)*skinWeight.w;}mat4 SM;`;
export class Crowd{
 constructor(scene,gltf,clips,max){this.T=[];this.clips=clips;gltf.scene.updateMatrixWorld(true);
  for(let i=0;;i++){let rig=null,me=null;gltf.scene.traverse(o=>{const n=o.userData.name||o.name;if(n===`p${i}_rig`)rig=o});if(!rig)break;rig.traverse(o=>{if(o.isSkinnedMesh)me=o});
   const R=clips.rig(rig,null);R.root=rig;R.L[clips.m.bones.indexOf('Bip01')]=rig;const bn=me.skeleton.bones,inv=me.skeleton.boneInverses,W=bn.length*3,F=clips.m.frames,D=new Float32Array(W*F*4),m=new THREE.Matrix4();rig.parent?.updateMatrixWorld(true);
   for(const c in clips.m.clips){const[f0,n,L]=clips.m.clips[c];for(let f=0;f<n;f++){clips.pose(R,c,f/(n-1)*L*.99999,1,false);rig.updateMatrixWorld(true);for(let j=0;j<bn.length;j++){m.multiplyMatrices(bn[j].matrixWorld,inv[j]);const e=m.elements,o=((f0+f)*W+j*3)*4;for(let r=0;r<3;r++){D[o+r*4]=e[r];D[o+r*4+1]=e[4+r];D[o+r*4+2]=e[8+r];D[o+r*4+3]=e[12+r]}}}}
   const tB=new THREE.DataTexture(D,W,F,THREE.RGBAFormat,THREE.FloatType);tB.needsUpdate=true;
   const g=me.geometry.clone(),fr=new THREE.InstancedBufferAttribute(new Float32Array(max*3),3);fr.setUsage(THREE.DynamicDrawUsage);g.setAttribute('aFr',fr);
   const mat=me.material.clone();mat.side=THREE.DoubleSide;if(mat.transparent||mat.alphaTest){mat.transparent=false;mat.alphaTest=.4}
   const inj=s=>{s.uniforms.tB={value:tB};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+SK).replace('void main() {','void main() {\nSM=sm(int(aFr.x))*(1.-aFr.z)+sm(int(aFr.y))*aFr.z;').replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(mat3(SM)*normal);').replace('#include <begin_vertex>','vec3 transformed=(SM*vec4(position,1.)).xyz;')};
   mat.onBeforeCompile=inj;mat.customProgramCacheKey=()=>'crowd';const o=new THREE.InstancedMesh(g,mat,max);o.frustumCulled=false;o.castShadow=o.receiveShadow=true;o.count=0;const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});dm.onBeforeCompile=inj;dm.customProgramCacheKey=()=>'crowdD';o.customDepthMaterial=dm;scene.add(o);this.T.push({o,fr})}
  this.max=max}
 begin(){for(const t of this.T)t.o.count=0}
 add(k,x,y,z,yaw,c,t,loop=true){if(this.vis&&!this.vis(x,z,9))return;const T=this.T[k%this.T.length],o=T.o,i=o.count;if(i>=this.max)return;const[f0,n,L]=this.clips.m.clips[c],u=(loop?((t%L)+L)%L:Math.min(L,Math.max(0,t)))/L*(n-1),a=Math.floor(u);T.fr.setXYZ(i,f0+a,f0+Math.min(n-1,a+1),u-a);o.setMatrixAt(i,M4.compose(P3.set(x,y,z),Q.setFromAxisAngle(UP,Math.PI-yaw),S1));o.count=i+1}
 end(){for(const t of this.T){t.o.instanceMatrix.needsUpdate=true;t.fr.needsUpdate=true}}
}
const R=Math.random,pick=a=>a[R()*a.length|0],ang=a=>Math.atan2(Math.sin(a),Math.cos(a));
const SAY={hi:['السلام عليكم','هلا والله','يا هلا','مساك الله بالخير','حياك الله','كيف الحال؟'],back:['وعليكم السلام','هلا بك','الله يحييك','طيب الحمدلله'],chat:['الجو اليوم زين على الكورنيش','تقهويت ولا باقي؟','الزحمة اليوم غير طبيعية','تبي فلوس؟ شوف الدوائر الصفراء في الخريطة','جربت الطيارة في المطار؟','انتبه من الدوريات إذا أسرعت','السيكل أسهل من السيارة في الحواري','البحر اليوم هادي'],warn:['انتبه!','شوي شوي يا أخوي!','وين رايح؟!','يا رجال هدّ السرعة!'],ow:['آخ!','يا ساتر!','ليش كذا؟!'],fight:['تعال هنا!','ما أخليك!','وش فيك أنت؟!'],flee:['اتركني!','ساعدوني!','الشرطة!'],win:['لا تعيدها','خلاص؟'],car:['سيارتي!','يا حرامي!','وقّف! سيارتي!']};
export{SAY,pick};
export class People{
 constructor(W){Object.assign(this,W);this.L=[];this.N=this.q.peds;this.b=[]}
 spawn(p,near){for(let k=0;k<6;k++){const a=R()*6.28,r=(near?12:32)+R()*(near?60:62),x=p.x+Math.sin(a)*r,z=p.z+Math.cos(a)*r,s=this.graph.snap(x,z,60,e=>this.graph.c[e]>0&&this.graph.c[e]<5);if(!s||s.d>40)continue;const o={e:s.e,a:s.a,s:s.s,side:R()<.5?1:-1,x:0,z:0,y:0,yaw:0,k:this.type(),sp:1.15+R()*.5,st:'walk',c:'walk',t:R()*9,ct:R()*9,hp:3,tm:0,greet:R()<.3};const q=this.path(o,0);o.x=q[0];o.z=q[1];if(Math.hypot(o.x-p.x,o.z-p.z)<(near?9:28)||this.city.push(o.x,o.z,.4)||this.coast(o.x,o.z)<3)continue;o.yaw=Math.atan2(q[2],-q[3]);
   const h=R();if(h<.13){o.st='stand';o.c='phone';o.tm=12+R()*25}else if(h<.2){o.st='stand';o.c='look';o.tm=9+R()*12}else if(h<.3&&this.L.length<this.N-1){o.st='stand';o.c='talk';o.tm=22+R()*30;const m={...o,k:this.type(),ct:R()*3,c:R()<.4?'laugh':'talk',hp:3};m.x+=Math.sin(o.yaw)*1.25;m.z-=Math.cos(o.yaw)*1.25;m.yaw=o.yaw+Math.PI;this.L.push(m)}
   this.L.push(o);return}}
 type(){const h=R();return h<.17?0:h<.40?1:h<.50?2:h<.58?3:h<.66?4:h<.74?5:h<.81?6:h<.93?7:8}
 path(o,ah){const g=this.graph;let s=o.s+ah,e=o.e,a=o.a;const q=g.pt(e,a,Math.max(0,Math.min(g.L[e],s))),f=(g.w[e]/2+1.25)*o.side;return[q[0]-q[3]*f,q[1]+q[2]*f,q[2],q[3]]}
 say(o,s,d=2.4){o.say=s;o.sayT=d}
 flee(o,x,z,d=6){if(o.st==='down')return;o.st='flee';o.tm=d;o.fx=x;o.fz=z}
 hurt(o,x,z,n=1,car){if(o.st==='down')return;o.hp-=n;const a=Math.atan2(o.x-x,-(o.z-z));if(o.hp<=0||car){o.st='down';o.c='fall';o.ct=0;o.tm=car?4.5:5.5;o.yaw=a+Math.PI;o.kb=car?Math.min(9,3+car*.45):2.4;this.say(o,pick(SAY.ow))}else{o.st='hit';o.c='hit';o.ct=0;o.tm=.55;o.yaw=a+Math.PI;o.kb=1.1;if(R()<.5)this.say(o,pick(SAY.ow),1.4)}o.ka=a}
 scare(x,z,r){for(const o of this.L)if(o.st!=='down'&&o.st!=='fight'&&Math.hypot(o.x-x,o.z-z)<r){this.flee(o,x,z,4+R()*4);if(R()<.3)this.say(o,pick(SAY.flee))}}
 update(dt,P,crowd){const g=this.graph;const near=this.L.length<this.N*.5;for(let k=0;k<3&&this.L.length<this.N&&!P.high;k++)this.spawn(P,near&&!this.warm);if(!near)this.warm=1;if(this.L.length<this.N*.3)this.warm=0;
  for(let i=this.L.length;i--;){const o=this.L[i],dx=o.x-P.x,dz=o.z-P.z,d=Math.hypot(dx,dz);if(d>125&&!o.cop||d>260){this.L.splice(i,1);continue}o.d=d;o.ct+=dt;if(o.sayT>0)o.sayT-=dt;let sp=0,want=null;
   // a car coming at them
   if(P.veh&&Math.abs(P.v)>3.5&&o.st!=='down'&&d<30&&P.y<3){const s=Math.sign(P.v),f=(dx*P.fx+dz*P.fz)*s,l=-dx*P.fz+dz*P.fx;const hl=P.len/2+.25,hw=P.wid+.28;if(Math.abs(dx*P.fx+dz*P.fz)<hl&&Math.abs(l)<hw){this.hurt(o,P.x-P.fx*s*3,P.z-P.fz*s*3,1,Math.abs(P.v));this.on.run(o);continue}
    if(f>0&&f<Math.abs(P.v)*1.25+2&&Math.abs(l)<1.9&&o.st!=='dodge'){o.st='dodge';o.tm=.9;o.dg=Math.sign(l)||1;if(R()<.6)this.say(o,pick(SAY.warn))}}
   switch(o.st){
    case'walk':{if(o.greet&&!P.veh&&d<3.4&&!P.wanted){o.greet=0;o.st='stand';o.c='wave';o.ct=0;o.tm=1.9;o.face=1;this.say(o,pick(SAY.hi));break}
     const L=g.L[o.e];sp=o.sp;const q=this.path(o,2.2);want=Math.atan2(q[0]-o.x,-(q[1]-o.z));const b=g.pt(o.e,o.a,0);o.s=Math.max(o.s,(o.x-b[0])*b[2]+(o.z-b[1])*b[3]);if(o.s>=L-.6){const n=g.other(o.e,o.a),c=[];for(let k=g.off[n];k<g.off[n+1];k++)if(g.adj[k]!==o.e&&g.c[g.adj[k]]>0)c.push(g.adj[k]);if(c.length){o.e=pick(c);o.a=n;o.s=0}else{o.a=n;o.s=0;o.side*=-1}}o.c='walk';o.rate=sp/1.4;break}
    case'stand':o.tm-=dt;if(o.face)o.yaw+=ang(Math.atan2(-dx,dz)-o.yaw)*Math.min(1,dt*7);if(o.tm<0){o.face=0;o.st='walk'}break;
    case'chat':o.yaw+=ang(Math.atan2(-dx,dz)-o.yaw)*Math.min(1,dt*7);o.tm-=dt;if(o.tm<0||d>5)o.st='walk';break;
    case'dodge':sp=4.2;o.tm-=dt;want=Math.atan2(-P.fz*o.dg,-P.fx*o.dg);o.c='run';if(o.tm<0){o.st='stand';o.c='angry';o.ct=0;o.tm=2.6;o.face=1}break;
    case'flee':sp=4.4;o.tm-=dt;want=Math.atan2(o.x-o.fx,-(o.z-o.fz))+Math.sin(o.ct*.9+i)*.5;o.c='run';if(o.tm<0){o.st='walk';const s=g.snap(o.x,o.z,80);if(s){o.e=s.e;o.a=s.a;o.s=s.s}}break;
    case'hit':o.tm-=dt;if(o.tm<0){if(o.k<7&&o.k!==9&&!o.coward&&(o.mad||R()<.7)){o.st='fight';o.mad=1;o.tm=16;o.pt=.6;this.say(o,pick(SAY.fight))}else{o.coward=1;this.flee(o,P.x,P.z,8);this.say(o,pick(SAY.flee))}}break;
    case'fight':{o.tm-=dt;if(P.veh||d>16||o.tm<0||P.ko>0){o.st='walk';o.mad=0;if(P.ko>0){o.st='stand';o.c='laugh';o.ct=0;o.tm=3;this.say(o,pick(SAY.win))}break}want=Math.atan2(-dx,dz);if(o.pn>0){o.pn-=dt;if(o.pn<.28&&!o.done){o.done=1;if(d<1.55)this.on.punched(o)}if(o.pn<=0)o.c='guard'}else if(d>1.15){sp=d>4?4.2:1.7;o.c=d>4?'run':'walk';o.rate=d>4?1:1.2}else{o.c='guard';o.pt-=dt;if(o.pt<0){o.c=R()<.5?'punchR':'punchL';o.ct=0;o.pn=.5;o.done=0;o.pt=.7+R()*1.1}}break}
    case'cop':{want=Math.atan2(-dx,dz);if(d>1.1){sp=d>2.5?5.1:1.6;o.c=sp>3?'run':'walk';o.rate=sp>3?1.4:1}else o.c='guard';if(!P.wanted||P.veh&&Math.abs(P.v)>6&&d>25){o.st='walk';o.cop=0;const s=g.snap(o.x,o.z,80);if(s){o.e=s.e;o.a=s.a;o.s=s.s}}break}
    case'down':o.tm-=dt;if(o.c==='fall'&&o.tm<1.2){o.c='getup';o.ct=0}if(o.tm<0){o.hp=2;if(o.k===9&&P.wanted)o.st='cop';else this.flee(o,P.x,P.z,7)}break}
   if(o.kb>0){o.x+=Math.sin(o.ka)*o.kb*dt;o.z-=Math.cos(o.ka)*o.kb*dt;o.kb=Math.max(0,o.kb-dt*7)}
   if(want!==null)o.yaw+=ang(want-o.yaw)*Math.min(1,dt*6);
   if(sp){if(!P.veh&&d<.75&&o.st==='walk'){o.x+=dx/(d||1)*dt*1.5;o.z+=dz/(d||1)*dt*1.5}const nx=o.x+Math.sin(o.yaw)*sp*dt,nz=o.z-Math.cos(o.yaw)*sp*dt;if(this.coast(nx,nz)<1){o.yaw+=Math.PI;o.st='walk';o.a=g.other(o.e,o.a);o.s=0}else{o.x=nx;o.z=nz}}
   if(d<60||(i+this.fr)%4===0){const h=this.city.push(o.x,o.z,.32);if(h){o.x=h[0];o.z=h[1]}}
   o.y=this.land(o.x,o.z)+.05;
   if(d<110){const r=o.c==='walk'?o.rate||1:o.c==='run'?(o.st==='cop'?1.5:1.4):1;if(r!==1)o.ct+=dt*(r-1);crowd.add(o.k,o.x,o.y,o.z,o.yaw,o.c,o.ct,!(o.c==='fall'||o.c==='getup'||o.c==='hit'||o.c==='punchR'||o.c==='punchL'))}}
  this.fr=(this.fr||0)+1}
}
